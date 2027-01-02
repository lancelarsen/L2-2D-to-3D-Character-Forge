import json
from pathlib import Path
import tempfile
import unittest

import numpy as np

import garment_check as check
import garment_support as support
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

    def test_excessive_gap_with_positive_clearance(self):
        limits={"inner edge":{"carrier":"chest pleat","p95_mm":6,"peak_mm":8},
                "free":"Below the last stitch at the waist"}
        counts={"rest":1,"Hover":3}
        spec=check.profile({"garments":{"sash":dict(counts,fit=limits,
            seams={"absent":"Single unsewn test strip over a pleat"})}})
        row=check.measure(self.s,self.p,self.p+[0.,0.,4.],self.t)
        poses={k:[support.sample([4.]*100) for _ in range(n)] for k,n in counts.items()}
        zones={"inner edge":{"carrier":"chest pleat","poses":poses}}
        data=dict(asset_sha="export",support_zones={"sash":zones},
                  layers={"sash":{k:check.summarize([row]*n) for k,n in counts.items()}})
        with tempfile.TemporaryDirectory() as tmp:
            def inspect():
                (Path(tmp)/"garment-results.json").write_text(json.dumps(data))
                return check.inspect(tmp,{"asset_sha":"export"},spec)
            self.assertEqual(len(inspect()),64)
            # A bad midpoint, one raised corner, a broad lift and penetration
            # must all fail despite the passing whole-garment clearance.
            for values in ([29.4]*100,[4.]*99+[32.1],[6.1]*100,[-.2]+[4.]*99):
                poses["Hover"][1]=support.sample(values)
                with self.assertRaises(ValueError):inspect()
            poses["Hover"][1]=support.sample([4.]*100)
            self.assertEqual(len(inspect()),64)
            zones["inner edge"]["carrier"]="nearby arm"
            with self.assertRaises(ValueError):inspect()
            zones["inner edge"]["carrier"]="chest pleat"
            poses["Hover"].pop()
            with self.assertRaises(ValueError):inspect()
            del data["support_zones"]
            with self.assertRaises(ValueError):inspect()

    def test_fit_inventory_and_units(self):
        for d in ([],[float("nan")],[float("inf")],[[1.]]):
            with self.assertRaises(ValueError):support.sample(d)
        for fit in (None,{},{"free":"none"},{"left":{"carrier":"body","p95_mm":5,"peak_mm":3}}):
            with self.assertRaises(ValueError):
                check.profile({"garments":{"sash":{"rest":1,"fit":fit}}})
        self.assertTrue(support.inspect({"free":"Loose below the waist seam"},{"rest":1},{}))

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
