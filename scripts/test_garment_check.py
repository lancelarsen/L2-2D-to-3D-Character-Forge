import json
from pathlib import Path
import tempfile
import unittest

import numpy as np

import garment_check as check
from garment_surface import Surface


class GarmentTest(unittest.TestCase):
    def setUp(self):
        self.p = np.array([[0.,0.,0.],[4.,0.,0.],[0.,4.,0.]])
        self.t = [[0,1,2]]
        self.s = Surface(self.p,self.t)

    def test_moving_support(self):
        cloth = self.p + [0,0,1]
        self.assertEqual(check.measure(self.s, self.p, cloth,self.t)['buried'],0)
        row = check.measure(self.s,self.p+[0,0,2],cloth,self.t)
        self.assertEqual(row['buried'],7)
        self.assertAlmostEqual(row['minimum'],-1)

    def test_center_crosses_when_vertices_clear(self):
        p = np.vstack([self.p, [1.3,1.3,2.]])
        s = Surface(p,[[0,1,3],[1,2,3],[2,0,3]])
        q = self.p+[0,0,1]
        self.assertEqual(check.measure(s,p,q,self.t,dense=False)['buried'],0)
        self.assertLess(check.measure(s,p,q,self.t)['minimum'],0)

    def test_refit_finds_new_nearest_part(self):
        p = np.vstack([self.p+[i*10,0,0] for i in range(24)])
        s = Surface(p,np.arange(len(p)).reshape(-1,3))
        v = p.copy()
        v[-3:] = self.p+[0,0,1.5]
        d, ids, *_ = s.contact(v,[[1,1,1]])
        self.assertEqual(d[0],-.5)
        self.assertEqual(ids[0,0],69)

    def test_invalid_geometry(self):
        for faces in [[],[[-1,1,2]],[[0,1,3]]]:
            with self.assertRaises(ValueError):
                Surface(self.p,faces)
        with self.assertRaises(ValueError):
            self.s.contact(self.p,[[0.,0.,np.nan]])

    def test_required_inventory(self):
        self.assertIsNone(check.profile({}))
        for bad in [None,{},{"absent":"none"},{"hem":{"walk":2}}]:
            with self.assertRaises(ValueError):
                check.profile({"anatomy":{"face":{}}, "garments":bad})

    def test_review_and_release(self):
        spec = {"edge":{"rest":1,"Run":2}}
        with tempfile.TemporaryDirectory() as tmp:
            f = Path(tmp)/"garment-results.json"
            r = check.measure(self.s,self.p,self.p+[0,0,1],self.t)
            report = dict(rest=check.summarize([r]),Run=check.summarize([r,r]))
            def verify(asset="model"):
                f.write_text(json.dumps(dict(asset_sha=asset,layers={"edge":report})))
                return check.inspect(tmp,{"asset_sha":"model"},spec)
            self.assertEqual(len(verify()),64)
            with self.assertRaises(ValueError):
                verify("old")
            report["Run"]["buried"] = 1
            with self.assertRaises(ValueError):
                verify()
            del report["Run"]
            with self.assertRaises(ValueError):
                verify()
