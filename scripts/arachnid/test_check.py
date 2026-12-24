import unittest

import trimesh
from check import check, inventory


class TestStance(unittest.TestCase):
    def setUp(self):
        self.scene = trimesh.Scene()
        self.p = {
            "legs": {},
            "palps": ["p", "q"],
            "fangs": ["f", "g"],
            "eyes": ["e", "i"],
            "eye_count": 2,
            "floor": 0,
            "tolerance": 0.001,
        }

        def add(name, y, r):
            part = trimesh.creation.icosphere(subdivisions=1, radius=r)
            self.scene.add_geometry(part.apply_translation([0, y, 0]), node_name=name)

        for n in "pqfgei":
            add(n, 2, 0.1)
        add("root", 2, 0.7)
        for s in ("L", "R"):
            for i in range(4):
                key = s + str(i + 1)
                add(key, 1.3, 0.69)
                add(key + "c", 0.5, 0.5)
                self.p["legs"][key] = {
                    "root": "root",
                    "chain": [key],
                    "claws": [key + "c"],
                    "planted": True,
                }

    def test_fewer_eyes_valid_and_floating_claw_reported(self):
        self.assertEqual(check(self.scene, self.p)["issues"], [])
        self.scene.graph.update(frame_to="R4c", translation=[0, 0.1, 0])
        self.assertIn("R4 ground", check(self.scene, self.p)["issues"])

    def test_palp_cannot_be_a_leg(self):
        self.p["legs"]["L1"]["chain"] = ["p"]
        with self.assertRaises(ValueError):
            inventory(self.p)

    def test_separation(self):
        self.scene.graph.update(frame_to="L2", translation=[1.7, 0, 0])
        self.assertIn("L2 seating", check(self.scene, self.p)["issues"])

    def hook_pair(self):
        self.scene.graph.update(frame_to="R4c", translation=[-0.51, 0, 0])
        part = trimesh.creation.icosphere(subdivisions=2, radius=0.5)
        self.scene.add_geometry(part.apply_translation([0.51, 0.5, 0]), node_name="R4d")
        leg = self.p["legs"]["R4"]
        leg.update(
            claws=["R4c", "R4d"], grounded_claws=["R4c", "R4d"], claw_axis=[1, 0, 0]
        )
        return leg

    def test_gap_uses_normalized_world_axis_with_either_sign(self):
        leg = self.hook_pair()
        for value in (1, -7, 1e200):
            leg["claw_axis"] = [value, 0, 0]
            report = check(self.scene, self.p)
            self.assertEqual(report["issues"], [])
            self.assertAlmostEqual(report["legs"]["R4"]["claw_axis_gap"], 0.02)
        leg["claw_axis"] = [0, 0, 1]
        report = check(self.scene, self.p)
        self.assertEqual(report["issues"], ["R4 claw clearance unresolved"])
        self.assertEqual(report["legs"]["R4"]["sampled_claw_overlaps"], [])

    def test_each_planned_contact_matters(self):
        leg = self.hook_pair()
        self.scene.graph.update(frame_to="R4d", translation=[0, 0.1, 0])
        self.assertEqual(check(self.scene, self.p)["issues"], ["R4 claw contacts"])
        leg["grounded_claws"] = ["R4c"]
        self.assertEqual(check(self.scene, self.p)["issues"], [])

    def test_overlap_reported_even_without_axis(self):
        leg = self.hook_pair()
        del leg["claw_axis"]
        self.scene.graph.update(frame_to="R4d", translation=[-0.41, 0, 0])
        report = check(self.scene, self.p)
        self.assertEqual(
            report["legs"]["R4"]["sampled_claw_overlaps"], [["R4c", "R4d"]]
        )

    def test_invalid_hook_plan(self):
        leg = self.hook_pair()
        for field, values in (
            ("grounded_claws", [[], ["R4c", "R4c"], ["R4"], "R4d"]),
            ("claw_axis", [[0, 0, 0], [1, 1], [1, float("nan"), 0]]),
        ):
            old = leg[field]
            for value in values:
                leg[field] = value
                with self.assertRaises(ValueError):
                    inventory(self.p)
            leg[field] = old


if __name__ == "__main__":
    unittest.main()
