"""Check isolation, backup gates and cleanup without accessing a real archive."""
from pathlib import Path
import json
import os
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

import model_temp as tasks


class ModelingTempTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.base = Path(folder.name).resolve()
        self.root = self.base / "job storage"
        self.root.mkdir()
        config = self.base / "temp.json"
        config.write_text(json.dumps({"root": str(self.root)}))
        self.enterContext(patch.object(tasks, "PREFERENCES", config))
        self.enterContext(patch.object(os, "environ", {**os.environ, tasks.WORK: ""}))
        self.a, self.b = tasks.start(), tasks.start()
        self.item = self.a / "scratch.tar"
        self.item.write_bytes(b"copy")

    def test_job_environment_and_inherited_temp(self):
        before = dict(os.environ)
        for job in (self.a, self.b):
            result = subprocess.check_output(
                [sys.executable, "-B", "-c", "import tempfile;print(tempfile.gettempdir())"],
                env=tasks.environment(job), text=True)
            self.assertEqual(Path(result.strip()), job)
        self.assertEqual(dict(os.environ), before)
        self.assertNotEqual(self.a, self.b)
        self.assertEqual(tasks.staging_parent(), self.root)
        tasks.PREFERENCES.unlink()
        with patch.object(tempfile, "gettempdir", return_value=str(self.base)):
            work = tasks.start()
            with patch.object(os, "environ", tasks.environment(work)):
                with patch.object(tempfile, "gettempdir", return_value=str(work)):
                    self.assertEqual(tasks.staging_parent(), work)

    def test_bad_root_fails_without_fallback(self):
        for invalid in ("relative", str(self.base / "missing"), str(self.item)):
            tasks.PREFERENCES.write_text(json.dumps({"root": invalid}))
            with self.assertRaises((ValueError, OSError)):
                tasks.start()

    def test_cleanup_checks_review_and_never_sweeps(self):
        other = self.b / self.item.name
        other.write_bytes(self.item.read_bytes())
        args = self.a, [self.item], []
        stamp = tasks.fingerprint(tasks.inventory(*args))
        with self.assertRaises(ValueError):
            tasks.cleanup(self.b, [other], [], stamp)
        for path in (other, self.a / ".." / self.a.name / self.item.name, self.a):
            with self.assertRaises(ValueError):
                tasks.inventory(self.a, [path], [])
        self.item.write_bytes(b"edit")
        with self.assertRaises(ValueError):
            tasks.cleanup(*args, stamp)
        self.assertEqual(self.item.read_bytes(), b"edit")
        self.item.write_bytes(b"copy")
        extra = self.a / "keep.txt"
        extra.touch()
        tasks.cleanup(*args, stamp)
        self.assertTrue(extra.is_file() and other.is_file())
        self.assertFalse(self.item.exists())

    def test_links_rejected(self):
        alias = self.a / "alias"
        try:
            alias.hardlink_to(self.item)
        except OSError:
            self.skipTest("Volume does not support hard links")
        with self.assertRaises(ValueError):
            tasks.inventory(self.a, [alias], [])
        alias.unlink()
        try:
            alias.symlink_to(self.b, target_is_directory=True)
        except OSError:
            return
        with self.assertRaises(ValueError):
            tasks.ordinary(alias)

    def test_pending_and_failed_backups_keep_files(self):
        trusted = self.base / "sync.py"
        paths = self.a / "review.txt"
        paths.write_text(str(self.base / "original"))
        args = self.a, [self.item, paths], []
        stamp = tasks.fingerprint(tasks.inventory(*args))
        for script, error in [
            ("raise SystemExit(1)", subprocess.CalledProcessError),
            ("print('1 changed source files')", ValueError),
            ("print('')", ValueError),
        ]:
            trusted.write_text(script)
            with self.assertRaises(error):
                tasks.cleanup(*args, stamp, trusted, paths)
            self.assertTrue(self.item.exists() and paths.exists())
        trusted.write_text("import sys\nif '--plan' in sys.argv: print('0 changed source files')\n")
        tasks.cleanup(*args, stamp, trusted, paths)
        self.assertFalse(self.a.exists())
        self.assertTrue(self.b.exists())


if __name__ == "__main__":
    unittest.main()
