"""Regression tests for local shape failures on an otherwise convincing model."""

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

import attachments
import inspection
import numpy as np
import review

LIMITS = {"mean_px": 2, "p95_px": 4, "peak_px": 5, "span_px": 8, "angle_deg": 15}


def example():
    source = np.zeros((120, 60, 4), dtype=np.uint8)
    source[:, 30:, 3] = 255
    return source, np.repeat(np.repeat(source, 2, axis=1), 2, axis=0)


def scan(source, render, name, top):
    spec = {"name": name, "box": [0, top, 60, 48], "edge": "left", "transition": LIMITS}
    spec["measurement"] = review.compare(spec, source, render, 2)
    return spec


class AttachmentTests(unittest.TestCase):
    def test_passing_global_mean_does_not_clear_a_local_kink(self):
        source, render = example()
        render[50:70, 42:60, 3] = 255
        global_error = inspection.boundaries(
            source[:, :, 3] > 0, render[::2, ::2, 3] > 0
        )
        self.assertLess(global_error["left"]["mean_px"], 1)
        root = scan(source, render, "Root", 12)
        control = scan(source, render, "Shaft", 60)
        self.assertEqual(root["measurement"]["status"], "Review")
        self.assertEqual(root["measurement"]["transition"]["peak_px"], 9)
        self.assertEqual(control["measurement"]["status"], "Within Tolerance")
        with TemporaryDirectory() as folder:
            audit = inspection.Inspection(Path(folder), False)
            item = {
                "id": "Side",
                "size": [60, 120],
                "details": [root, control],
                "studies": [],
            }
            audit.view(item, source, render, render, None, 2, {}, [])
            self.assertEqual(len(audit.blockers), 1)
            self.assertIn("detail/Side/Root", audit.blockers[0])

    def test_direction_alone_can_fail_and_an_intentional_bend_can_pass(self):
        a = np.full(64, 20.0)
        b = a.copy()
        b[19:23] += 3
        self.assertEqual(attachments.measure(a, b, 50, LIMITS)["failed"], ["angle_deg"])
        self.assertTrue(attachments.measure(b, b, 50, LIMITS)["passed"])
        # Limits are exclusive. A single spike must not disappear in the percentile.
        self.assertIn(
            "peak_px", attachments.measure(a, b, 50, dict(LIMITS, peak_px=3))["failed"]
        )

    def test_shared_misses_clipping_and_invalid_rules(self):
        for value in (0, 50, np.inf, np.nan):
            a = np.full(60, 25.0)
            a[13] = value
            result = attachments.measure(a, a, 50, LIMITS)
            self.assertFalse(result["passed"])
            self.assertEqual(result["first_invalid"], 13)
        for change in (
            {"mean_px": float("nan")},
            {"peak_px": True},
            {"span_px": 30},
            {"typo": 2},
        ):
            with self.assertRaises(ValueError):
                attachments.measure(a, a, 50, dict(LIMITS, **change))

    def test_independent_views_control_and_contact_decision(self):
        source, render = example()
        with TemporaryDirectory() as folder:
            audit = inspection.Inspection(Path(folder), False)
            refs = {
                "profile": "detail/Side/Root",
                "control": "detail/Side/Shaft",
                "seat": "detail/Rear/Seat",
                "oblique": "detail/Turn/Seat",
            }
            for key in refs.values():
                audit.cases[key] = {"image": "capture.png"}
            root = scan(source, render, "Root", 12)
            control = scan(source, render, "Shaft", 60)
            audit.cases[refs["profile"]]["detail"] = root
            audit.cases[refs["control"]]["detail"] = control
            with self.assertRaises(ValueError):
                audit.attachments({})
            audit.attachments({"Tail": refs})
            self.assertIn("attachment/Tail/curve", audit.cases)
            key = "attachment/Tail/fit"
            note = {
                "decision": "inferred",
                "observed": "The opening behind the tail was hidden.",
            }
            self.assertTrue(inspection.findings({key: audit.cases[key]}, {key: note}))
            for bad in ("view/Rear", "detail/Missing/Turn", refs["seat"]):
                with self.assertRaises(ValueError):
                    audit.attachments({"Tail": dict(refs, oblique=bad)})
            control["box"][1] = 59
            with self.assertRaises(ValueError):
                audit.attachments({"Tail": refs})
            control["box"][1] = 60
            del root["measurement"]["transition"]
            with self.assertRaises(ValueError):
                audit.attachments({"Tail": refs})


if __name__ == "__main__":
    unittest.main()
