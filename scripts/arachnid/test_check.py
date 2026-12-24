import unittest
import trimesh
from check import check,inventory

class TestStance(unittest.TestCase):
    def setUp(self):
        self.scene=trimesh.Scene()
        self.p=dict(legs={},palps=['p','q'],fangs=['f','g'],eyes=['e','i'],eye_count=2,floor=0,tolerance=.001)
        def add(name,y,r):
            part=trimesh.creation.icosphere(subdivisions=1,radius=r)
            self.scene.add_geometry(part.apply_translation([0,y,0]),node_name=name)
        for n in 'pqfgei': add(n,2,.1)
        add('root',2,.7)
        for s in ('L','R'):
            for i in range(4):
                key=s+str(i+1)
                add(key,1.3,.69)
                add(key+'c',.5,.5)
                self.p['legs'][key]=dict(root='root',chain=[key],claws=[key+'c'],planted=True)

    def test_fewer_eyes_valid_and_floating_claw_reported(self):
        self.assertEqual(check(self.scene,self.p)['issues'],[])
        self.scene.graph.update(frame_to='R4c',translation=[0,.1,0])
        self.assertIn('R4 ground',check(self.scene,self.p)['issues'])

    def test_palp_cannot_be_a_leg(self):
        self.p['legs']['L1']['chain']=['p']
        with self.assertRaises(ValueError): inventory(self.p)

    def test_separation(self):
        self.scene.graph.update(frame_to='L2',translation=[1.7,0,0])
        self.assertIn('L2 seating',check(self.scene,self.p)['issues'])

if __name__=='__main__': unittest.main()
