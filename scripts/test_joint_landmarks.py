import copy
import math
import unittest

import numpy as np
from joint_landmarks import check


def sample():
    # A right-angle bend. The surface stays ten units in front of the joint.
    r = 10 / math.sqrt(2)
    joint = {
        "proximal": [[0, 40, 0], [0, 40, 0]],
        "pivot": [[0, 0, 0]] * 2,
        "distal": [[0, -40, 0], [0, 0, -40]],
        "lateral": [[1, 0, 0]] * 2,
        "surface": [[0, 0, 10], [0, -r, r]],
        "target": [0, 0, 10],
        "tolerance": [1, 1, 1],
        "min_bend_degrees": 45,
        "min_slide": 2,
    }
    return {
        "units": "mm",
        "frames": ["Bind", "Flex"],
        "required": ["L", "R"],
        "joints": {"L": joint, "R": copy.deepcopy(joint)},
    }


class TestLandmarks(unittest.TestCase):
    def test_depth_and_pose_invariance(self):
        data = sample()
        right = data["joints"]["R"]
        for key in ("proximal", "pivot", "distal", "surface", "lateral"):
            # Rotate the entire chain and translate only the positions.
            offset = 0 if key == "lateral" else np.array([11, 25, 39])
            right[key] = (np.roll(right[key], 1, axis=1) + offset).tolist()
        right["target"] = [[0, 0, 10], [0, 0, 10]]
        self.assertTrue(check(data)["passed"])

    def test_matching_wrong_knees_with_fixed_lengths(self):
        data = sample()
        for joint in data["joints"].values():
            joint["surface"][0][1] += 12
        result = check(data)
        self.assertFalse(result["passed"])
        for side in result["joints"].values():
            self.assertEqual(side["failures"], ["axial"])
            self.assertEqual(side["worst"]["axial"]["frame"], "Bind")

    def test_stuck_on_either_segment_despite_wide_position_budget(self):
        for segment, point in [("proximal", [0, 0, 10]), ("distal", [0, -10, 0])]:
            data = sample()
            joint = data["joints"]["L"]
            joint["surface"][1] = point
            joint["tolerance"] = [20, 20, 20]
            results = check(data)["joints"]
            self.assertTrue(results["R"]["passed"])
            self.assertEqual(
                results["L"]["failures"], [f"insufficient movement relative to {segment}"]
            )

    def test_bend_coverage_and_wrong_depth(self):
        data = sample()
        data["joints"]["L"]["min_bend_degrees"] = 100
        data["joints"]["R"]["surface"][1][2] += 5
        report = check(data)["joints"]
        self.assertIn("insufficient bend range", report["L"]["failures"])
        self.assertIn("depth", report["R"]["failures"])

    def test_sweep_rejects_unrelated_export_and_changed_tracks(self):
        data = sample()
        files = {"model.glb": "a" * 64, "jump.bin": "b" * 64}
        with self.assertRaises(ValueError):
            check(data, files)
        data["files"] = files
        self.assertTrue(check(data, files)["passed"])
        for key in files:
            with self.assertRaises(ValueError):
                check(data, {**files, key: "c" * 64})

    def test_missing_side_or_unlabeled_bind(self):
        data = sample()
        del data["joints"]["R"]
        with self.assertRaises(ValueError):
            check(data)
        data = sample()
        data["frames"][0] = "Unknown"
        with self.assertRaises(ValueError):
            check(data)

    def test_invalid_measurements(self):
        for field, value in [
            ("pivot", [[0, 0, 0]]),
            ("lateral", [[0, 1, 0]] * 2),
            ("proximal", [[0, 0, 0]] * 2),
            ("tolerance", [1, -1, 2]),
            ("target", [0, None, 1]),
            ("surface", [[0, 0, True]] * 2),
            ("min_slide", float("nan")),
            ("min_bend_degrees", 0),
        ]:
            with self.subTest(field=field), self.assertRaises(ValueError):
                data = sample()
                data["joints"]["L"][field] = value
                check(data)


if __name__ == "__main__":
    unittest.main()
