import json
import unittest
import tempfile
import subprocess
import sys
from pathlib import Path
import harness as h

class SyntheticAudit(unittest.TestCase):
    def setUp(self):
        self.settings=json.loads((h.HERE/'settings.json').read_text())
        self.cards=json.loads((h.HERE/'cards.json').read_text())
        self.rows=h.run(self.settings,self.cards)
    def test_balanced(self):
        self.assertEqual(15,len(self.rows))
        self.assertTrue(all(row['control_pass'] and row['perturbation_detected']for row in self.rows))
        self.assertEqual(len(self.rows),len({r['card']for r in self.rows}))
    def test_reproducible(self):
        self.assertEqual(self.rows,h.run(self.settings,self.cards))
    def test_edge_incidence(self):
        self.assertEqual(h.open_edges([(0,1,2)]),3)
        self.assertEqual(h.open_edges([(0,1,2),(1,2,3)]),4)
    def test_grid(self):
        self.assertEqual(20,h.largest_clear(set(),5,4))
        self.assertEqual(8,h.largest_clear({(2,i)for i in range(4)},5,4))
        self.assertEqual(0,h.largest_clear({(0,0)},1,1))
    def test_pairs_are_insufficient(self):
        row=next(x for x in self.rows if x['card']==23)
        self.assertEqual(row['details']['covered_pairs'],[12,12])
        self.assertEqual((row['control'],row['perturbed']),(8,7))
    def test_relaxed_gate_produces_a_miss(self):
        with tempfile.TemporaryDirectory() as tmp:
            f=Path(tmp)/'settings.json';out=Path(tmp)/'out.json'
            f.write_text(json.dumps(dict(self.settings,subtitle_overlap_allowed_ms=10)))
            p=subprocess.run([sys.executable,str(h.HERE/'harness.py'),'--settings',str(f),'--output',str(out)],capture_output=True)
            self.assertEqual(p.returncode,1)
            rows=json.loads(out.read_text())['results']
            self.assertEqual([r['card'] for r in rows if not r['perturbation_detected']],[14])
if __name__=='__main__':unittest.main()
