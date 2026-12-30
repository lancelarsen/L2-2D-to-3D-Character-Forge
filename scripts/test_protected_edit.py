import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from PIL import Image
from protected_edit import compare, read_png


class ProtectedEdit(unittest.TestCase):
    def setUp(self):
        self.source = Image.new("RGBA", (8, 6), (80, 30, 200, 255))
        self.edit = self.source.copy()
        self.mask = Image.new("L", self.source.size)
        self.mask.paste(255, (3, 2, 7, 5))

    def test_edit_must_change_something_inside(self):
        self.assertFalse(compare(self.source, self.edit, self.mask)["localized"])
        self.edit.putpixel((3, 2), (80, 30, 201, 255))
        result = compare(self.source, self.edit, self.mask)
        self.assertEqual(result, dict(localized=True, changed_inside=1, changed_outside=0, outside_box=None))

    def test_one_changed_protected_pixel_in_any_channel(self):
        self.edit.putpixel((4, 3), (80, 30, 200, 0))
        for pixel in [(79, 30, 200, 255), (80, 30, 200, 254)]:
            self.edit.putpixel((7, 5), pixel)
            result = compare(self.source, self.edit, self.mask)
            self.assertFalse(result["localized"])
            self.assertEqual(result["changed_outside"], 1)
            self.assertEqual(result["outside_box"], (7, 5, 8, 6))

    def test_bad_or_unregistered_masks(self):
        for mask in (Image.new("L", (8, 6)), Image.new("1", (8, 6), 1),
                     self.mask.resize((7, 6)), self.mask.convert("RGB")):
            with self.assertRaises(ValueError):
                compare(self.source, self.edit, mask)
        self.mask.putpixel((4, 3), 128)
        with self.assertRaises(ValueError):
            compare(self.source, self.edit, self.mask)

    def test_file_precision_and_frames(self):
        self.edit.putpixel((1, 1), (0, 0, 0, 255))
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "capture.png"
            self.source.save(path)
            self.assertEqual(read_png(path).tobytes(), self.source.tobytes())
            self.source.save(path, save_all=True, append_images=[self.edit])
            with self.assertRaisesRegex(ValueError, "single-frame"):
                read_png(path)
            Image.new("I;16", (8, 6)).save(path)
            with self.assertRaisesRegex(ValueError, "RGB8"):
                read_png(path, mask=True)
            self.mask.save(path)
            self.assertEqual(read_png(path, mask=True).tobytes(), self.mask.tobytes())
