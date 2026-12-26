import tempfile
import unittest
from pathlib import Path

from install_skills import install, ROOT, FILES


class InstallTests(unittest.TestCase):
    def test_install_repeat_and_protect_edits(self):
        with tempfile.TemporaryDirectory() as temp:
            dest = Path(temp)
            self.assertEqual(install(dest), len(list((ROOT / "skills").glob("l2-*"))))
            self.assertTrue((dest / "l2-arachnid-anatomy/SKILL.md").is_file())
            self.assertTrue((dest / "l2-animal-anatomy/SKILL.md").is_file())
            self.assertTrue((dest / "l2-character-skin/SKILL.md").is_file())
            self.assertTrue((dest / "l2-character-anatomy/SKILL.md").is_file())
            self.assertTrue((dest / "l2-character-hair/SKILL.md").is_file())
            self.assertTrue((dest / "l2-voice-acting/SKILL.md").is_file())
            self.assertEqual(install(dest), 0)
            for folder in dest.iterdir():
                for name in FILES:
                    self.assertEqual((folder/name).read_bytes(),
                                     (ROOT/"skills"/folder.name/name).read_bytes())
            custom = dest / "l2-character-rigging/SKILL.md"
            custom.write_text("keep my edits")
            with self.assertRaises(ValueError):
                install(dest)
            self.assertEqual(custom.read_text(), "keep my edits")

    def test_upgrade_and_unmanaged_collision(self):
        with tempfile.TemporaryDirectory() as temp:
            source, dest = Path(temp)/"src", Path(temp)/"dest"
            skill = source/"l2-example"
            (skill/"agents").mkdir(parents=True)
            for name in FILES:
                (skill/name).write_text("one")
            install(dest, source)
            (skill/"SKILL.md").write_text("two")
            install(dest, source)
            self.assertEqual((dest/skill.name/"SKILL.md").read_text(), "two")
            (dest/skill.name/".l2-installed.json").unlink()
            with self.assertRaises(ValueError):
                install(dest, source)
