"""Keep modeling scratch files together and retire only reviewed, verified copies."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import stat
import subprocess
import sys
import tempfile
import uuid

PREFERENCES = (Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex")
               / "l2-2d-to-3d-character-forge" / "temp.json")
WORK = "L2_MODEL_WORK"


def ordinary(path):
    """Reject redirects at every level, including junctions on Windows."""
    path = Path(path)
    if not path.is_absolute() or ".." in path.parts:
        raise ValueError(f"Expected an absolute path without traversal: {path}")
    for part in (*reversed(path.parents), path):
        info = part.lstat()
        if stat.S_ISLNK(info.st_mode) or getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT:
            raise ValueError(f"Redirected path: {part}")
    if path.resolve(strict=True) != path:
        raise ValueError(f"Unexpected resolved path: {path}")
    return path


def root():
    try:
        settings = json.loads(PREFERENCES.read_text(encoding="utf-8-sig"))
    except FileNotFoundError:
        path = Path(tempfile.gettempdir()).resolve(strict=True)
        # A nested tool inherits the job itself as its OS temporary folder.
        if os.environ.get(WORK) and Path(os.environ[WORK]) == path:
            return path.parent
        return path
    if not isinstance(settings, dict) or not isinstance(settings.get("root"), str):
        raise ValueError(f"Expected an absolute root in {PREFERENCES}")
    path = ordinary(settings["root"])
    if not path.is_dir() or path == path.parent:
        raise ValueError(f"Use a dedicated temporary directory: {path}")
    return path


def start():
    folder = root() / ("model-" + uuid.uuid4().hex)
    folder.mkdir(mode=0o700)
    return folder


def job(folder):
    folder = ordinary(folder)
    if (folder.parent != root() or not folder.is_dir()
            or not re.fullmatch(r"model-[a-f0-9]{32}", folder.name)):
        raise ValueError(f"Expected a modeling job under the configured root: {folder}")
    return folder


def staging_parent():
    if os.environ.get(WORK):
        return job(os.environ[WORK])
    return root()


def environment(folder):
    path = str(job(folder))
    return dict(os.environ, TEMP=path, TMP=path, TMPDIR=path, L2_MODEL_WORK=path)


def git(folder, *args):
    return subprocess.check_output(["git", "--no-optional-locks", "-C", str(folder), *args],
                                   encoding="utf-8", stderr=subprocess.DEVNULL).strip()


def viewer_state(path):
    """Accept only a clean detached Forge worktree, never a permanent repository."""
    if not re.fullmatch(r"l2-viewer-[a-f0-9]{32}", path.name) or not ordinary(path / ".git").is_file():
        raise ValueError(f"Unrecognized viewer worktree: {path}")
    common = ordinary(git(path, "rev-parse", "--path-format=absolute", "--git-common-dir"))
    admin = ordinary(git(path, "rev-parse", "--absolute-git-dir"))
    if (common.name != ".git" or admin.parent != common / "worktrees"
            or Path(git(path, "rev-parse", "--show-toplevel")) != path
            or Path(ordinary(admin / "gitdir").read_text().strip()) != path / ".git"
            or (admin / "locked").exists() or git(path, "rev-parse", "--abbrev-ref", "HEAD") != "HEAD"
            or git(path, "status", "--porcelain", "--ignored", "--untracked-files=all")):
        raise ValueError(f"Keep active or changed viewer: {path}")
    return str(common.parent), git(path, "rev-parse", "--verify", "HEAD")


def inventory(folder, files, viewers):
    folder = job(folder)
    state = {"job": str(folder), "files": {}, "viewers": {}}
    for name in viewers:
        path = ordinary(name)
        if path.parent != folder:
            raise ValueError("Expected the viewer directly inside this job")
        state["viewers"][path.name] = viewer_state(path)
    for name in files:
        path = ordinary(name)
        rel = path.relative_to(folder)
        if (not path.is_file() or path.stat().st_nlink != 1 or ".git" in rel.parts
                or any((p / ".git").exists() for p in path.parents if p.is_relative_to(folder))
                or any(":" in part for part in rel.parts)):
            raise ValueError(f"Expected a disposable file outside Git worktrees: {path}")
        with path.open("rb") as stream:
            h = hashlib.sha256()
            for block in iter(lambda: stream.read(1024 * 1024), b""):
                h.update(block)
        state["files"][rel.as_posix()] = h.hexdigest()
    return state


def fingerprint(state):
    return hashlib.sha256(json.dumps(state, sort_keys=True).encode()).hexdigest()


def verify_sources(folder, sync, source_list):
    """Finish an immediate or deferred private sync before retiring the job."""
    script, sources = ordinary(sync), ordinary(source_list)
    if not sources.read_text(encoding="utf-8-sig").strip():
        raise ValueError("Expected the reviewed nonempty source list")
    command = [sys.executable, "-B", str(script)]
    env = environment(folder)
    subprocess.run([*command, "--verify"], cwd=script.parent, env=env, check=True)
    plan = subprocess.check_output([*command, "--plan", "--list", str(sources)],
                                   cwd=script.parent, env=env, text=True)
    # The sync tool also exits successfully when it finds outstanding changes.
    if plan.strip() != "0 changed source files":
        raise ValueError("Source coverage is incomplete. Retain this job and check the backup plan.")


def check_tree(path):
    # Git ignores empty directories. Never traverse a link or remove a surprise entry.
    expected = set(git(path, "ls-files", "-z").rstrip("\0").split("\0")) | {".git"}
    allowed_dirs = {p for name in expected for p in (path / name).parents}
    stack = [path]
    while stack:
        for child in stack.pop().iterdir():
            info = child.lstat()
            if (stat.S_ISLNK(info.st_mode)
                    or getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT):
                raise ValueError(f"Keep redirected entry: {child}")
            if stat.S_ISDIR(info.st_mode) and child in allowed_dirs:
                stack.append(child)
            elif (stat.S_ISREG(info.st_mode) and info.st_nlink == 1
                  and child.relative_to(path).as_posix() in expected):
                expected.remove(child.relative_to(path).as_posix())
            else:
                raise ValueError(f"Keep unexpected entry: {child}")
    if expected:
        raise ValueError(f"Incomplete viewer worktree: {path}")


def cleanup(folder, files, viewers, verified, sync=None, source_list=None):
    """The caller supplies the pre-backup fingerprint only after all backups pass."""
    state = inventory(folder, files, viewers)
    if fingerprint(state) != verified:
        raise ValueError("The reviewed job, names, content or viewer revision changed")
    if sync or source_list:
        if (not sync or not source_list
                or ordinary(source_list).relative_to(folder).as_posix() not in state["files"]):
            raise ValueError("Supply --sync and a --source-list included in the reviewed files")
        verify_sources(folder, sync, source_list)
        if inventory(folder, files, viewers) != state:
            raise ValueError("Job changed during backup verification")
    for name in state["viewers"]:
        check_tree(folder / name)
    before = shutil.disk_usage(folder).free
    for name, pair in state["viewers"].items():
        path = ordinary(folder / name)
        owner, _ = pair
        if viewer_state(path) != pair:
            raise ValueError(f"Viewer changed: {path}")
        git(owner, "worktree", "remove", str(path))
        if path.exists() or f"worktree {path.as_posix()}" in git(owner, "worktree", "list", "--porcelain").splitlines():
            raise ValueError(f"Check viewer registration: {path}")
    dirs = {folder}
    for name, digest in state["files"].items():
        path = folder / name
        if inventory(folder, [path], [])["files"][name] != digest:
            raise ValueError(f"File changed: {path}")
        path.unlink()
        dirs.update(p for p in path.parents if p.is_relative_to(folder))
    for path in sorted(dirs, key=lambda p: len(p.parts), reverse=True):
        if not any(ordinary(path).iterdir()):
            path.rmdir()
    print(f"Free bytes before {before}, after {shutil.disk_usage(folder.parent).free}")
    if folder.exists():
        print(f"Kept unlisted files or directories in {folder}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    commands.add_parser("start")
    run = commands.add_parser("run")
    run.add_argument("folder", type=Path)
    run.add_argument("command", nargs=argparse.REMAINDER)
    for name in ("record", "cleanup"):
        sub = commands.add_parser(name)
        sub.add_argument("folder", type=Path)
        sub.add_argument("--file", action="append", default=[])
        sub.add_argument("--viewer", action="append", default=[])
        if name == "cleanup":
            sub.add_argument("--verified", required=True, help="Recorded fingerprint after backup verification")
            sub.add_argument("--sync", type=Path, help="Trusted private source sync.py after a successful sync")
            sub.add_argument("--source-list", type=Path, help="Reviewed list used for that sync")
    args = parser.parse_args()
    try:
        if args.action == "start":
            print(start())
        elif args.action == "run":
            if not args.command:
                parser.error("Specify a modeling command")
            return subprocess.call(args.command, env=environment(args.folder))
        elif args.action == "record":
            print(fingerprint(inventory(args.folder, args.file, args.viewer)))
        else:
            cleanup(args.folder, args.file, args.viewer, args.verified, args.sync, args.source_list)
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    raise SystemExit(main())
