import unittest
from PIL import Image
from visible_parts import inspect_siblings


def mask(*indices):
    image = Image.new("L", (8, 1))
    for x in indices:
        image.putpixel((x, 0), 255)
    return image


class VisiblePartsTests(unittest.TestCase):
    def test_shared_pixels_are_counted_once_but_assignments_are_not(self):
        parts = {"one": mask(0, 1, 2), "two": mask(1, 2, 3), "three": mask(2, 4)}
        result = inspect_siblings(parts, mask(0, 1, 2, 3, 4))
        self.assertEqual(result["shared_pixels"], 2)
        self.assertEqual(result["duplicate_assignments"], 3)
        self.assertEqual(result["worst_error_lower_bound_percent"], 37.5)
        self.assertFalse(result["disjoint"])
        self.assertFalse(result["exact_partition"])
        self.assertEqual(inspect_siblings(dict(reversed(list(parts.items())))),
                         inspect_siblings(parts))

    def test_partial_membership_is_distinct_from_overlap(self):
        parts = {"one": mask(0, 1), "two": mask(2, 3)}
        self.assertNotIn("exact_partition", inspect_siblings(parts))
        result = inspect_siblings(parts, mask(0, 1, 2, 4, 5))
        self.assertTrue(result["disjoint"])
        self.assertEqual(result["outside_parent_pixels"], 1)
        self.assertEqual(result["unassigned_parent_pixels"], 2)
        self.assertFalse(result["exact_partition"])

    def test_threshold_and_binary_masks(self):
        digit = mask(0)
        digit.putpixel((1, 0), 128)
        digit.putpixel((2, 0), 127)
        result = inspect_siblings({"one": digit, "two": mask(2).convert("1")}, mask(0, 1, 2))
        self.assertTrue(result["exact_partition"])
        self.assertEqual(result["worst_error_lower_bound_percent"], 0)

    def test_invalid_masks_and_missing_siblings(self):
        for bad in [mask(), mask(1).convert("RGB"), mask(1).resize((8, 2))]:
            with self.assertRaises(ValueError):
                inspect_siblings({"one": mask(0), "two": bad})
            with self.assertRaises(ValueError):
                inspect_siblings({"one": mask(0), "two": mask(1)}, bad)
        for bad in [{}, {"one": mask(0)}]:
            with self.assertRaises(ValueError):
                inspect_siblings(bad)


if __name__ == "__main__":
    unittest.main()
