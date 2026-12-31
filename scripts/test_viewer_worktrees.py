"""Exercise temporary viewer staging with local Git repositories only."""
from contextlib import ExitStack, redirect_stdout
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

import fit
import gallery
import model_temp
import viewer_github


def git(folder, *args):
    return subprocess.run(["git", *args], cwd=folder, capture_output=True,
                          text=True, check=True).stdout.strip()


class ViewerWorktreeTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix="viewer test ")
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        stack = ExitStack()
        self.addCleanup(stack.close)
        stack.enter_context(patch.object(tempfile, "gettempdir", return_value=str(self.root)))
        stack.enter_context(patch.object(model_temp, "PREFERENCES", self.root / "temp.json"))
        stack.enter_context(patch.object(model_temp.os, "environ", {**model_temp.os.environ, model_temp.WORK: ""}))
        stack.enter_context(patch.object(gallery, "PREFERENCES", self.root / "sites.json"))
        self.project = self.root / "character"
        self.owner = self.root / "viewer"
        self.owner.mkdir()
        git(self.owner, "init", "--initial-branch=main")
        git(self.owner, "config", "user.name", "Viewer Test")
        git(self.owner, "config", "user.email", "test@example.org")
        git(self.owner, "config", "commit.gpgsign", "false")
        (self.owner / ".openai").mkdir()
        fit.save(self.owner / ".openai/hosting.json",
                 {"project_id": "test", "static": {"directory": "dist"}})
        (self.owner / "dist").mkdir()
        (self.owner / "dist/index.html").write_text("Published")
        git(self.owner, "add", "-f", ".openai/hosting.json", "dist/index.html")
        git(self.owner, "commit", "-m", "Viewer")
        self.sha = git(self.owner, "rev-parse", "HEAD")
        self.settings = dict(project_id="test", checkout=str(self.owner), after_verified_turn=True)
        fit.save(gallery.PREFERENCES, {str(self.project): self.settings})

    def prepare(self):
        output = io.StringIO()
        args = ["gallery.py", "--project", str(self.project), "--prepare-checkout"]
        with patch.object(sys, "argv", args), redirect_stdout(output):
            gallery.main()
        return Path(output.getvalue().strip())

    def test_preferred_root_and_job_cleanup(self):
        scratch = self.root / "model temp"
        scratch.mkdir()
        fit.save(model_temp.PREFERENCES, {"root": str(scratch)})
        independent = self.prepare()
        self.assertEqual(independent.parent, scratch)
        job = model_temp.start()
        with patch.object(model_temp.os, "environ", model_temp.environment(job)):
            stage = self.prepare()
        self.assertEqual(stage.parent, job)
        bundle = job / "site.tar"
        bundle.write_bytes(b"release")
        args = job, [bundle], [stage]
        stamp = model_temp.fingerprint(model_temp.inventory(*args))
        ignored = stage / "build"
        ignored.mkdir()
        with self.assertRaises(ValueError):
            model_temp.cleanup(*args, stamp)
        ignored.rmdir()
        index = stage / "dist/index.html"
        index.write_text("Changed")
        with self.assertRaises(ValueError):
            model_temp.cleanup(*args, stamp)
        self.assertTrue(bundle.exists())
        git(stage, "restore", "--", "dist/index.html")
        model_temp.cleanup(*args, stamp)
        self.assertFalse(job.exists())
        self.assertNotIn(stage.name, git(self.owner, "worktree", "list"))
        self.assertTrue(independent.exists())
        self.assertTrue(self.owner.exists())

    def test_two_releases_share_objects_and_isolate_files_and_indexes(self):
        original = self.owner / "dist/index.html"
        original.write_text("Active work")
        a, b = self.prepare(), self.prepare()
        self.assertNotEqual(a, b)
        for stage in (a, b):
            self.assertTrue((stage / ".git").is_file())
            self.assertEqual(viewer_github.common_dir(stage), self.owner / ".git")
            self.assertEqual(git(stage, "rev-parse", "--abbrev-ref", "HEAD"), "HEAD")
            self.assertEqual((stage / "dist/index.html").read_text(), "Published")
            gallery.scheduled(self.project, stage, False)
        (a / "dist/index.html").write_text("Next version")
        git(a, "add", "dist/index.html")
        self.assertFalse(git(b, "status", "--porcelain"))
        self.assertFalse(git(self.owner, "diff", "--cached", "--name-only"))
        git(a, "commit", "-m", "Viewer release")
        release = git(a, "rev-parse", "HEAD")
        self.assertNotEqual(release, self.sha)
        self.assertEqual(git(b, "show", release + ":dist/index.html"), "Next version")
        self.assertEqual(git(self.owner, "rev-parse", "HEAD"), self.sha)
        self.assertEqual(original.read_text(), "Active work")
        git(self.owner, "worktree", "remove", str(b))
        self.assertFalse(b.exists())
        self.assertTrue(a.is_dir())

    def test_private_viewer_uses_backed_up_ref_and_rejects_wrong_origin(self):
        self.settings["private_github"] = {"id": 42, "repository": "example/gallery"}
        git(self.owner, "remote", "add", "origin", "https://github.com/example/gallery.git")
        git(self.owner, "update-ref", "refs/remotes/origin/main", self.sha)
        (self.owner / "dist/index.html").write_text("Private draft")
        git(self.owner, "commit", "-am", "Do not publish")
        stage = viewer_github.prepare_checkout(self.settings)
        self.assertEqual(git(stage, "rev-parse", "HEAD"), self.sha)
        git(self.owner, "remote", "set-url", "--push", "origin", "https://github.com/example/other.git")
        with self.assertRaisesRegex(ValueError, "origin"):
            viewer_github.prepare_checkout(self.settings)

    def test_completed_release_survives_worktree_removal_and_seeds_next_release(self):
        backup = self.root / "backup.git"
        git(self.root, "init", "--bare", "--initial-branch=main", str(backup))
        git(self.owner, "remote", "add", "origin", str(backup))
        git(self.owner, "push", "origin", "main")
        self.settings["private_github"] = {"id": 42, "repository": "example/gallery"}
        fit.save(gallery.PREFERENCES, {str(self.project): self.settings})
        run = viewer_github.command

        def local_only(site, *args):
            if args[0] == "gh":
                return json.dumps(dict(id=42, full_name="example/gallery", private=True,
                                       visibility="private", default_branch="main"))
            if args[1:3] == ("remote", "get-url"):
                self.assertEqual(Path(run(site, *args)), backup)
                return "https://github.com/example/gallery.git"
            return run(site, *args)

        with patch.object(viewer_github, "command", local_only):
            stage = self.prepare()
            (stage / "dist/index.html").write_text("Deployed")
            git(stage, "commit", "-am", "Release")
            commit = git(stage, "rev-parse", "HEAD")
            gallery.scheduled(self.project, stage, True, commit)
            self.assertEqual(git(backup, "rev-parse", "main"), commit)
            git(self.owner, "worktree", "remove", str(stage))
            self.assertEqual(git(self.owner, "rev-parse", "HEAD"), self.sha)
            self.assertEqual((self.prepare() / "dist/index.html").read_text(), "Deployed")

    def test_wrong_site_or_missing_binding_creates_nothing(self):
        before = git(self.owner, "worktree", "list", "--porcelain")
        for settings in (None, {}, dict(self.settings, project_id="other")):
            with self.assertRaises(ValueError):
                viewer_github.prepare_checkout(settings)
        self.assertEqual(git(self.owner, "worktree", "list", "--porcelain"), before)

    def test_duplicate_history_and_attached_branches_cannot_stage(self):
        other = self.root / "independent"
        git(self.root, "clone", "--no-local", str(self.owner), str(other))
        branch = self.root / "attached"
        git(self.owner, "worktree", "add", "-b", "codex/test", str(branch))
        for site in (other, branch):
            with self.assertRaisesRegex(ValueError, "--prepare-checkout"):
                gallery.scheduled(self.project, site, False)
            with self.assertRaisesRegex(ValueError, "--prepare-checkout"):
                gallery.publish_files(site, [], self.project)
            self.assertFalse(git(site, "status", "--porcelain"))
        gallery.scheduled(self.project, self.owner, False)


if __name__ == "__main__":
    unittest.main()
