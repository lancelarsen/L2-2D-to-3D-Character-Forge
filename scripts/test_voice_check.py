"""Behavior checks for private speaker selections and planned dialogue."""

import hashlib
import json
import tempfile
import unittest
from pathlib import Path

from voice_check import check


class VoiceCheckTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        root = Path(folder.name)
        self.voice = root / "voice.json"
        self.script = root / "script.json"
        self.ref = root / "approved.wav"
        self.ref.write_bytes(b"approved take")
        self.voice.write_text(json.dumps({
            "voice_id": "actor",
            "reference": self.ref.name,
            "reference_sha256": hashlib.sha256(self.ref.read_bytes()).hexdigest(),
        }))
        self.take = {"voice_id": "actor", "seconds": 3.2, "transcript": [
            {"start": .15, "end": 1.22, "text": "[gently] Almost."},
            {"start": 1.84, "end": 2.91, "text": "[pitch lifts] There!"},
        ]}

    def assess(self, takes, line="Almost. There!"):
        self.script.write_text(json.dumps(takes))
        return check(self.voice, self.script, line)

    def test_planned_pause_and_tail_exclude_direction(self):
        self.assertEqual(self.assess(self.take), [
            {"cues": 2, "planned_gaps_s": [.62], "planned_tail_s": .29}])
        self.assertEqual(len(self.assess([self.take, self.take])), 2)

    def test_switching_speaker_or_replacing_reference_fails(self):
        with self.assertRaisesRegex(ValueError, "Take 2.*Speaker"):
            self.assess([self.take, dict(self.take, voice_id="second")])
        self.ref.write_bytes(b"different audio")
        with self.assertRaisesRegex(ValueError, "reference"):
            self.assess(self.take)

    def test_changed_line_and_unclosed_cue_fail(self):
        with self.assertRaisesRegex(ValueError, "words"):
            self.assess(self.take, "Already there!")
        self.take["transcript"][0]["text"] = "[quietly Almost."
        with self.assertRaisesRegex(ValueError, "brackets"):
            self.assess(self.take)

    def test_invalid_windows_and_empty_scripts_fail(self):
        for start, end in [(1, 2), (2, 2), (3, 4), (True, 3), (2, float("nan"))]:
            with self.subTest(start=start, end=end), self.assertRaises(ValueError):
                self.take["transcript"][1].update(start=start, end=end)
                self.assess(self.take)
        with self.assertRaises(ValueError):
            self.assess([])
        with self.assertRaisesRegex(ValueError, "Invalid cue 1"):
            self.assess(dict(self.take, transcript=["Almost. There!"]))


if __name__ == "__main__":
    unittest.main()
