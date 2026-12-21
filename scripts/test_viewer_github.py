"""Exercise release receipts and real Git pushes against a local bare repository."""
from contextlib import ExitStack
import json
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

import fit
import gallery
import viewer_github


class ViewerBackupTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.site = self.root / "viewer"
        self.remote = self.root / "backup.git"
        self.config = self.root / "sites.json"
        self.project = self.root / "character"
        self.repository = "example/gallery"
        self.info = dict(id=42, full_name=self.repository, private=True,
                         visibility="private", default_branch="main")
        self.settings = dict(project_id="test", after_verified_turn=True,
                             private_github=dict(repository=self.repository, id=42))
        fit.save(self.config, {str(self.project): self.settings})
        stack = ExitStack()
        self.addCleanup(stack.close)
        stack.enter_context(patch.object(gallery, "PREFERENCES", self.config))
        self.queue = gallery.queue_path(self.project)
        self.receipt = {"id": "model", "version": 1}
        fit.save(self.queue, {"model": {"staged": self.receipt}})
        self.site.mkdir()
        self.git("init", "--initial-branch=main")
        self.git("init", "--bare", "--initial-branch=main", str(self.remote))
        self.git("config", "user.name", "Test")
        self.git("config", "user.email", "test@example.invalid")
        self.git("config", "commit.gpgsign", "false")
        (self.site / ".openai").mkdir()
        (self.site / "dist").mkdir()
        fit.save(self.site / ".openai/hosting.json", {"project_id": "test"})
        fit.save(self.site / "dist/catalog.json", {"models": [self.receipt]})
        self.git("add", "-f", ".openai/hosting.json", "dist/catalog.json")
        self.git("commit", "-m", "Published viewer")
        self.sha = self.git("rev-parse", "HEAD")
        self.url = f"https://github.com/{self.repository}.git"
        self.calls = []
        stack.enter_context(patch.object(viewer_github, "command", self.local_command))

    def git(self, *args):
        return subprocess.run(["git", *args], cwd=self.site, capture_output=True,
                              text=True, check=True).stdout.strip()

    def local_command(self, site, *args):
        self.assertEqual(site, self.site)
        self.calls.append(args)
        if args[0] == "gh":
            self.assertEqual(args, ("gh", "api", "--hostname", "github.com",
                                    "repos/example/gallery"))
            return json.dumps(self.info)
        self.assertEqual(args[0], "git")
        if args[1:3] == ("remote", "add"):
            self.assertEqual(args[-1], "https://github.com/example/gallery.git")
            return self.git("remote", "add", "origin", str(self.remote))
        if args[1:3] == ("remote", "get-url"):
            return self.url
        if args[1] in ("push", "ls-remote"):
            self.assertEqual(self.git("remote", "get-url", "origin"), str(self.remote))
        return self.git(*args[1:])

    def finish(self):
        gallery.scheduled(self.project, self.site, True, self.sha)

    def test_release_then_site_only_edit_and_retry(self):
        self.finish()
        self.assertFalse(fit.read(self.queue))
        self.assertEqual(self.git("ls-remote", "origin", "refs/heads/main").split()[0], self.sha)
        self.queue.unlink()
        (self.site / "dist/index.html").write_text("New viewer")
        self.git("add", "-f", "dist/index.html")
        self.git("commit", "-m", "Site only")
        self.sha = self.git("rev-parse", "HEAD")
        self.finish()
        self.finish()
        self.assertFalse(self.queue.exists())
        self.assertEqual(self.git("ls-remote", "origin", "refs/heads/main").split()[0], self.sha)

    def test_only_the_confirmed_private_repository_can_receive_source(self):
        for field, value in (("id", 43), ("full_name", "other/gallery"), ("private", False),
                             ("visibility", "public"), ("default_branch", "other")):
            with patch.dict(self.info, {field: value}), self.assertRaises(ValueError):
                self.finish()
        self.url = "https://github.com/example/wrong.git"
        with self.assertRaisesRegex(ValueError, "origin"):
            self.finish()
        self.assertFalse(any(call[1] == "push" for call in self.calls))
        self.assertTrue(fit.read(self.queue))

    def test_reject_missing_sha_mismatched_release_and_local_edits(self):
        for commit in (None, "HEAD", "0" * 40):
            with self.assertRaises(ValueError):
                gallery.scheduled(self.project, self.site, True, commit)
        (self.site / "dist/index.html").write_text("Unpublished")
        with self.assertRaisesRegex(ValueError, "clean"):
            self.finish()
        self.assertFalse(any(call[0] == "gh" for call in self.calls))
        self.assertTrue(fit.read(self.queue))

    def test_remote_mismatch_or_failed_push_keeps_receipts(self):
        def fail(site, *args):
            if args[1] == "push":
                raise ValueError("push rejected")
            return self.local_command(site, *args)

        def mismatch(site, *args):
            if args[1] == "ls-remote":
                return "wrong refs/heads/main"
            return self.local_command(site, *args)

        for cmd in (fail, mismatch):
            with patch.object(viewer_github, "command", cmd), self.assertRaises(ValueError):
                self.finish()
            self.assertTrue(fit.read(self.queue))
        self.finish()
        self.assertFalse(fit.read(self.queue))

    def test_no_network_on_unconfigured_or_unpublished_updates(self):
        self.queue.unlink()
        gallery.scheduled(self.project, self.site, False)
        self.settings.pop("private_github")
        fit.save(self.config, {str(self.project): self.settings})
        gallery.scheduled(self.project, self.site, True)
        self.assertEqual(self.calls, [])


if __name__ == "__main__":
    unittest.main()
