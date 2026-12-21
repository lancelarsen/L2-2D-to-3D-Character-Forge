"""Back up a verified Sites release to its owner's opted-in private repository."""
import json
import os
from pathlib import Path
import re
import subprocess

from fit import require


def command(site, *args):
    env = dict(os.environ, GIT_TERMINAL_PROMPT="0", GH_PROMPT_DISABLED="1",
               GCM_INTERACTIVE="Never")
    result = subprocess.run(args, cwd=site, env=env, capture_output=True,
                            encoding="utf-8", errors="replace")
    if result.returncode:
        # A Git error message can contain a credential-bearing URL.
        raise ValueError(f"Viewer backup failed at {args[0]} {args[1]} "
                         f"(exit {result.returncode}). Check access and branch history, then retry.")
    return result.stdout.strip()


def push_release(site, settings, commit):
    """Run after live verification, before any publication receipts are cleared."""
    target = settings["private_github"]
    require(isinstance(target, dict) and set(target) == {"repository", "id"},
            "Set private_github to the approved repository name and numeric ID")
    repo, identity = target["repository"], target["id"]
    require(isinstance(repo, str) and re.fullmatch(r"[A-Za-z0-9-]+/[A-Za-z0-9_.-]+", repo)
            and repo.split("/")[1] not in (".", "..") and type(identity) is int and identity > 0,
            "Expected GitHub OWNER/REPO and a positive repository ID")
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

    url = f"https://github.com/{repo}.git"
    info = json.loads(command(site, "gh", "api", "--hostname", "github.com", f"repos/{repo}"))
    require(info["id"] == identity and info["full_name"] == repo and info["private"] is True
            and info["visibility"] == "private" and info["default_branch"] == "main",
            "GitHub must confirm the configured private repository and main branch")
    if "origin" not in git("remote").splitlines():
        git("remote", "add", "origin", url)
    require(git("remote", "get-url", "--all", "origin") == url
            and git("remote", "get-url", "--push", "--all", "origin") == url,
            "Viewer origin must point only to the configured private GitHub repository")
    ref = "refs/heads/main"
    git("push", "--no-follow-tags", "--no-recurse-submodules", "origin", f"{commit}:{ref}")
    require(git("ls-remote", "--heads", "origin", ref).split() == [commit, ref],
            "GitHub main does not match the deployed source. Check for a newer release.")
    check_source()
    print(f"Verified private viewer backup https://github.com/{repo}/commit/{commit}")
