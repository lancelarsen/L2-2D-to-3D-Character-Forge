"""Controls for moving cloth, hand articulation and independent visual findings."""
import unittest
from pathlib import Path

import numpy as np
from deformation import check, cloth, hand
from inspection import Inspection, findings


def rotate(points, angle):
    c, s = np.cos(angle), np.sin(angle)
    return points @ np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])


def drape(bend, fold):
    y, x = np.mgrid[0:4, -2:3]
    samples = []
    for t in np.linspace(0., 1., 21):
        # A travelling rigid panel, a bending strip or a sheet with moving corners.
        z = t * (bend * y**2 + fold * x**2 * y)
        samples.append(rotate(np.stack((x, y, z), axis=-1), t) + t)
    return np.array(samples)


def pose(curl):
    xyz = [[0, 0, 0]]
    for i in range(5):
        root = np.array([i-2, 1 if not i else 4, 0])
        xyz.append(root)
        for j in range(3):
            a = (j+1) * curl
            root = root + [0, np.cos(a), np.sin(a)]
            xyz.append(root)
    return np.array(xyz)


class DeformationTests(unittest.TestCase):
    def test_rigid_swing_and_scale_do_not_count_as_cloth(self):
        panel = drape(0, 0)
        panel[::2] *= 2
        result = cloth(panel, .1, .1)
        self.assertFalse(result["bend"]["passed"])
        self.assertFalse(result["hem"]["passed"])

    def test_lengthwise_bow_with_frozen_hem(self):
        result = cloth(drape(.25, 0), 1, 1)
        self.assertTrue(result["bend"]["passed"])
        self.assertFalse(result["hem"]["passed"])
        self.assertFalse(result["passed"])

    def test_moving_folds_and_inventory(self):
        panels = {"front": drape(.25, .15), "back": drape(.15, .08)}
        def measure(s):
            return cloth(s, 1, 1)
        self.assertTrue(check(panels, ["front", "back"], measure)["passed"])
        for names in ([], ["front"], ["front", "front", "back"], ["front", "back", "sleeve"]):
            with self.assertRaises(ValueError):
                check(panels, names, measure)

    def test_wrist_rotation_cannot_pass_for_articulation(self):
        samples = [rotate(pose(0), t) + t for t in np.linspace(0, 2, 17)]
        result = hand(samples, 1, 1e-8)
        self.assertEqual(len(result["joints"]), 15)
        self.assertTrue(all(not j["passed"] for j in result["joints"].values()))

    def test_joints_and_fixed_lengths(self):
        samples = np.array([rotate(pose(t), t) + t for t in np.linspace(0, .6, 21)])
        self.assertTrue(hand(samples, 5, 1e-8)["passed"])
        samples[-1, -1, 2] += .5
        result = hand(samples, 5, 1e-8)
        self.assertFalse(result["passed"])
        self.assertEqual(result["joints"]["little/DIP"]["drift_frame"], 20)

    def test_single_rigid_finger_in_flexing_hand(self):
        samples = np.array([pose(t) for t in np.linspace(0, .6, 21)])
        for i, t in enumerate(np.linspace(0, .6, 21)):
            finger = samples[0, 5:9]
            samples[i, 5:9] = rotate(finger - finger[0], t) + finger[0]
        joints = hand(samples, 5, 1e-8)["joints"]
        self.assertEqual([name for name, j in joints.items() if not j["passed"]],
                         ["index/PIP", "index/DIP"])

    def test_missing_degenerate_or_nonfinite_samples(self):
        for bad in [np.zeros((4, 21, 3)), np.ones((2, 21, 3)), np.ones((4, 20, 3)),
                    np.full((5, 21, 3), np.inf)]:
            with self.assertRaises(ValueError):
                hand(bad, 1, .001)
        for bad in [drape(1, 1)[:, :, :2], np.zeros((5, 3, 3, 3)), np.full((4, 3, 3, 3), np.nan)]:
            with self.assertRaises(ValueError):
                cloth(bad, 1, 1)
        with self.assertRaises(ValueError):
            cloth(drape(1, 1), 0, 1)

    def test_two_hands_need_separate_clay_and_contact_findings(self):
        audit = Inspection(Path("."), True)
        refs = ["detail/Top/Palm", "study/Bottom/Back", "view/Edge"]
        portraits = [f"detail/Angle{i}/Head" for i in range(7)]
        audit.cases = {k: {"image": str(i)} for i, k in enumerate(refs + portraits)}
        audit.anatomy({"Left Hand": refs, "right_hand": refs, "Face": portraits})
        self.assertIn("face/Face/eyes", audit.cases)
        self.assertFalse(audit.blockers)
        keys = [k for k in audit.cases if k.startswith("hand/")]
        self.assertEqual(len(keys), 12)
        self.assertIn("hand/Left Hand/sections", keys)
        self.assertIn("hand/right_hand/sections", keys)
        notes = {key: {"decision":"pass", "observed":f"Distinct measured observation on {key}"}
                 for key in audit.cases}
        self.assertFalse(findings(audit.cases, notes))
        notes["hand/right_hand/thumb"] = {}
        self.assertIn("hand/right_hand/thumb", findings(audit.cases, notes)[0])

    def test_named_hand_views_must_be_distinct(self):
        audit = Inspection(Path("."), True)
        refs = {"palm": "detail/A/Grip", "back": "study/B/Nails", "edge": "view/C"}
        audit.cases = {k: {"image": str(i)} for i, k in enumerate(refs.values())}
        audit.anatomy({"Left": refs})
        self.assertEqual(audit.cases["anatomy/Left"]["views"], refs)
        self.assertIn("hand/Left/tips", audit.cases)
        self.assertFalse(audit.blockers)
        with self.assertRaisesRegex(ValueError, "separate cameras"):
            audit.anatomy({"Left": {**refs, "edge": refs["palm"]}})

    def test_full_body_angles_cannot_replace_two_hand_closeups(self):
        audit = Inspection(Path("."), True)
        refs = ["detail/Front/Grip", "view/Rear", "view/Side"]
        audit.cases = {k: {"image": str(i)} for i, k in enumerate(refs)}
        audit.anatomy({"Right Hand": refs})
        self.assertIn("Right Hand", audit.blockers[0])
