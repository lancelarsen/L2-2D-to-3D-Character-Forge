"""Share the bound viewer's Git storage and back up verified Sites releases."""
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile
import uuid

from fit import require


def command(site, *args):
    env = dict(os.environ, GIT_TERMINAL_PROMPT="0", GH_PROMPT_DISABLED="1",
               GCM_INTERACTIVE="Never")
    result = subprocess.run(args, cwd=site, env=env, capture_output=True,
                            encoding="utf-8", errors="replace")
    if result.returncode:
        # A Git error message can contain a credential-bearing URL.
        raise ValueError(f"Viewer operation failed at {args[0]} {args[1]} "
                         f"(exit {result.returncode}). Check access and branch history, then retry.")
    return result.stdout.strip()


def private_target(settings):
    target = settings["private_github"]
    require(isinstance(target, dict) and set(target) == {"repository", "id"},
            "Set private_github to the approved repository name and numeric ID")
    repo, identity = target["repository"], target["id"]
    require(isinstance(repo, str) and re.fullmatch(r"[A-Za-z0-9-]+/[A-Za-z0-9_.-]+", repo)
            and repo.split("/")[1] not in (".", "..") and type(identity) is int and identity > 0,
            "Expected GitHub OWNER/REPO and a positive repository ID")
    return repo, identity, f"https://github.com/{repo}.git"


def check_origin(site, url):
    require(command(site, "git", "remote", "get-url", "--all", "origin") == url
            and command(site, "git", "remote", "get-url", "--push", "--all", "origin") == url,
            "Viewer origin must point only to the configured private GitHub repository")


def viewer_root(settings):
    path = settings.get("checkout") if settings else None
    require(isinstance(path, str) and Path(path).is_absolute(),
            "Set checkout to the absolute path of the durable viewer in sites.json")
    return Path(path).resolve(strict=True)


def common_dir(site):
    require(not any(os.environ.get(key) for key in (
        "GIT_DIR", "GIT_COMMON_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE",
        "GIT_OBJECT_DIRECTORY", "GIT_ALTERNATE_OBJECT_DIRECTORIES")),
        "Open the viewer without Git directory, index or object storage overrides")
    top = command(site, "git", "rev-parse", "--show-toplevel")
    require(Path(top).resolve() == site, "Expected the root of a viewer checkout")
    return Path(command(site, "git", "rev-parse", "--path-format=absolute", "--git-common-dir"))


def check_staging(site, settings):
    """Keep existing one-time and unbound Sites independent."""
    if not settings or "checkout" not in settings:
        return
    root = viewer_root(settings)
    site = site.resolve()
    if site != root:
        require(common_dir(site) == root / ".git"
                and command(site, "git", "rev-parse", "--abbrev-ref", "HEAD") == "HEAD",
                "Use --prepare-checkout for a detached worktree sharing the bound viewer's history")


def prepare_checkout(settings):
    """Create an isolated working directory before the Sites helper opens source."""
    root = viewer_root(settings)
    require(common_dir(root) == root / ".git" and (root / ".git").is_dir(),
            "Use the durable viewer repository as the worktree owner")
    # A private viewer may have newer published history than its checked-out branch.
    # Never seed a release with local, unpublished commits from that branch.
    ref = "HEAD"
    if "private_github" in settings:
        _, _, url = private_target(settings)
        check_origin(root, url)
        ref = "refs/remotes/origin/main"
    commit = command(root, "git", "rev-parse", "--verify", ref + "^{commit}")
    manifest = json.loads(command(root, "git", "show", commit + ":.openai/hosting.json"))
    require(settings.get("project_id") and manifest["project_id"] == settings["project_id"],
            "Wrong committed Site identity")
    site = Path(tempfile.gettempdir()).resolve() / ("l2-viewer-" + uuid.uuid4().hex)
    require(not site.is_relative_to(root), "Use a temporary directory outside the viewer")
    try:
        command(root, "git", "worktree", "add", "--detach", str(site), commit)
        check_staging(site, settings)
        require(command(site, "git", "rev-parse", "HEAD") == commit
                and not command(site, "git", "status", "--porcelain"),
                "Expected a clean viewer worktree at the selected revision")
    except (OSError, ValueError) as error:
        raise ValueError(f"{error} Inspect {site} before retrying.") from error
    return site


def push_release(site, settings, commit):
    """Run after live verification, before any publication receipts are cleared."""
    repo, identity, url = private_target(settings)
    require(isinstance(commit, str) and re.fullmatch(r"[0-9a-f]{40}", commit),
            "Pass --deployed-commit with the full source SHA of the verified Site version")

    def git(*args):
        return command(site, "git", *args)

    def check_source():
        require(git("rev-parse", "HEAD") == commit and not git("status", "--porcelain"),
                "The viewer must be clean and match the deployed commit")

    require(Path(git("rev-parse", "--show-toplevel")).resolve() == site.resolve(),
            "The Site must have its own Git checkout")
    check_source()
    manifest = json.loads(git("show", commit + ":.openai/hosting.json"))
    require(manifest["project_id"] == settings["project_id"], "Wrong committed Site identity")

    info = json.loads(command(site, "gh", "api", "--hostname", "github.com", f"repos/{repo}"))
    require(info["id"] == identity and info["full_name"] == repo and info["private"] is True
            and info["visibility"] == "private" and info["default_branch"] == "main",
            "GitHub must confirm the configured private repository and main branch")
    if "origin" not in git("remote").splitlines():
        git("remote", "add", "origin", url)
    check_origin(site, url)
    ref = "refs/heads/main"
    git("push", "--no-follow-tags", "--no-recurse-submodules", "origin", f"{commit}:{ref}")
    require(git("ls-remote", "--heads", "origin", ref).split() == [commit, ref],
            "GitHub main does not match the deployed source. Check for a newer release.")
    check_source()
    print(f"Verified private viewer backup https://github.com/{repo}/commit/{commit}")
