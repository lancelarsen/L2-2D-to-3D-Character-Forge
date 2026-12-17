import unittest
import numpy as np
from PIL import Image
from sweep import compare


class RegressionTest(unittest.TestCase):
    def test_erased_engraving_including_last_tile(self):
        for row, col in [(3, 4), (15, 15)]:
            pixels = np.full((640, 640), 127, dtype=np.uint8)
            plain = Image.fromarray(pixels.copy())
            patch = pixels[40*row:40*(row+1), 40*col:40*(col+1)]
            patch[::2] = 224
            patch[1::2] = 30
            art = Image.fromarray(pixels)
            self.assertIn([row, col], compare(art, plain)["detail_loss"])
            self.assertFalse(compare(art, art)["detail_loss"])

    def test_darkening(self):
        a = Image.new("L", (80, 80), 120)
        b = a.copy()
        b.paste(30, (0, 0, 40, 40))
        self.assertEqual(compare(a, b)["darker"], [[0, 0]])


if __name__ == "__main__":
    unittest.main()
