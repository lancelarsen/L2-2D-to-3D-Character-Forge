import unittest
from PIL import Image, ImageOps
from reference_masks import LIMITS, evaluate, compare


class ReferenceChecks(unittest.TestCase):
    def test_exact_limits_fail(self):
        for kind in LIMITS:
            cap = 3 if kind == "face" else 5
            for multiplier in (1, 2):
                same = 100 - multiplier * cap
                opposing = multiplier == 2
                self.assertEqual(evaluate(kind, same, 100, opposing)["status"],
                                 "conflict" if opposing else "repair")
                self.assertEqual(evaluate(kind, same + 1, 100, opposing)["status"],
                                 "review" if opposing else "within_limit")

    def test_opposing_masks_and_digit_gaps(self):
        mask = Image.new("L", (20, 20))
        mask.paste(255, (2, 2, 12, 12))
        back = ImageOps.mirror(mask)
        self.assertEqual(compare("hand", mask, back, True)["error_percent"], 0)
        mask.paste(0, (4, 2, 6, 8))
        self.assertEqual(compare("hand", mask, back, True)["status"], "conflict")
        self.assertEqual(compare("hand", mask, back, True)["intersection"], 88)

    def test_body_and_leg_targets_are_separate_from_the_release_floor(self):
        for kind in ("body", "leg"):
            for n in (950, 960, 979, 980, 989, 990, 1000):
                row = evaluate(kind, n, 1000)
                self.assertEqual(row["target_met"], n >= 980)
                self.assertEqual(row["stretch_met"], n >= 990)
                self.assertEqual(row["status"] == "within_limit", n > 950)
                self.assertNotIn("target_met", evaluate(kind, n, 1000, True))

    def test_invalid_masks(self):
        mask = Image.new("L", (20, 20))
        mask.putpixel((1, 1), 255)
        for bad in (mask.convert("RGB"), mask.resize((2, 2)), Image.new("L", mask.size),
                    Image.new("L", mask.size, 255)):
            with self.assertRaises(ValueError):
                compare("foot", mask, bad)
