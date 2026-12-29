"""Run with python3 -B test_word_sphere.py. No native renderer required."""
import copy
import json
import math
import unittest
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'filmwork'/'kit'))
import word_sphere as ws

ROOT=Path(__file__).resolve().parents[1]/'filmwork/unit10-build/spec'
class TestWordSphere(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.g=json.loads((ROOT/'sphere.json').read_text(encoding='utf8'))
        cls.source={'words':cls.g['vocabulary']}

    def test_topology(self):
        result=ws.validate(self.g)
        self.assertEqual((result['directions'],result['trunks']),(500,9))
        self.assertGreater(result['smallest_tip_separation_degrees'],7.9)
        self.assertEqual(result['edges'],647)
        self.assertEqual(sum(n['word_count'] for n in self.g['nodes'].values() if n['level']==1),500)

    def test_registered_bearings_and_namesakes(self):
        g=self.g
        self.assertEqual(ws.route(g,'boat')[:4],ws.route(g,'house')[:4])
        self.assertEqual(ws.physical_route(g,'boat')[:-1],ws.physical_route(g,'canoe')[:-1])
        self.assertEqual(ws.direction(g,'BOAT'),(1.,0.,0.))
        for w,hub in [('idea',2),('invention',3)]:
            p=ws.route(g,w)
            v=g['nodes'][p[hub]]['direction']
            self.assertGreater(ws.dot(ws.direction(g,w),v),math.cos(math.radians(5.)))
            self.assertEqual(g['nodes'][p[hub]]['label'],w)
        self.assertEqual(ws.route(g,'origin')[-1],'word:origin')
        self.assertEqual(ws.route(g,'origin')[0],'origin')
        self.assertEqual(ws.route(g,'new')[1],'grammar:adjectives')
        self.assertEqual(ws.route(g,'newness')[1],'grammar:nouns')
        self.assertNotIn('boatness',g['index'])

    def test_census_and_continuity(self):
        g=self.g
        self.assertEqual(len(ws.physical_union(g,list(g['index']))),len(g['nodes'])-1)
        self.assertEqual(len(ws.physical_union(g,['boat','boat','house'])),6)
        for k,node in g['nodes'].items():
            if k=='origin':continue
            p=ws.edge_points(g,k,physical=True)
            ix=ws.physical_route(g,k)[-2]
            self.assertLess(ws.length(ws.sub(p[0],g['nodes'][ix]['xyz'])),1.e-7)
            self.assertLess(ws.length(ws.sub(p[-1],node['xyz'])),1.e-7)
        self.assertEqual(ws.physical_route(g,'boat')[4],ws.BOAT_LOCAL)
        for key in ws.physical_route(g,'boat'):
            self.assertLess(min(ws.length(ws.sub(p,g['nodes'][key]['xyz'])) for p in ws.path_points(g,'boat')),1.e-7)

    def test_rebuild_preserves_existing_addresses(self):
        rebuilt=ws.solve(self.source,self.g['radius'])
        self.assertEqual(self.g['nodes'],rebuilt['nodes'])
        mirrored=ws.solve({'words':list(reversed(self.source['words']))},self.g['radius'])
        self.assertEqual(mirrored['geometry_sha256'],self.g['geometry_sha256'])

    def test_negative_controls(self):
        dup=copy.deepcopy(self.source)
        dup['words'][-1]=dup['words'][0]
        with self.assertRaises(ValueError):ws.solve(dup)
        missing=copy.deepcopy(self.source)
        missing['words'].pop()
        with self.assertRaises(ValueError):ws.solve(missing)
        wrong=copy.deepcopy(self.g)
        wrong['nodes']['word:boat']['xyz'][2]+=.01
        with self.assertRaises(AssertionError):ws.validate(wrong)
        with self.assertRaises(KeyError):ws.direction(self.g,'unlisted spelling')
        fork=copy.deepcopy(self.source)
        house=next(r for r in fork['words'] if r['word']=='house')
        house['path'][2]='different branch'
        with self.assertRaises(ValueError):ws.solve(fork)
if __name__=='__main__':unittest.main(verbosity=2)
