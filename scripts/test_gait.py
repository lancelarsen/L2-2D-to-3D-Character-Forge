import unittest

import numpy as np
from gait import measure


class StrideTest(unittest.TestCase):
    def test_delayed_gaze_and_tall_hat(self):
        x = np.sin(np.arange(100)*np.pi/50)
        for delay in (-3, 5):
            r = measure(1., x, .8*x, 30 + .35*np.roll(x, delay), 1.2*x)
            self.assertAlmostEqual(r["lag_ms"], 10*delay)
            self.assertAlmostEqual(r["gaze"]["relative_to_pelvis"], .35)
            self.assertAlmostEqual(r["crown"]["relative_to_pelvis"], 1.2)

    def test_fixed_gaze_has_no_phase(self):
        x = np.arange(33)
        self.assertIsNone(measure(1., x, x, x*0, x)["lag_ms"])
        with self.assertRaises(ValueError):
            measure(1., x*0, x, x, x)
        with self.assertRaises(ValueError):
            measure(1., x, x, x*np.nan, x)
