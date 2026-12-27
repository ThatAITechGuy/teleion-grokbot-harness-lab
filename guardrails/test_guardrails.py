import unittest,guardrails,json
class Guardrails(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.engine={};cls.examples=guardrails.examples(cls.engine)
 def test_source_and_coverage(self):
  cards,e=guardrails.build()
  self.assertEqual(len(cards),40)
  self.assertEqual(set(e['cases']),{f'{group}{n:02}' for group in 'DAREL' for n in range(1,9)})
  self.assertTrue(all(x['passed'] for x in self.examples.values()))
  self.assertEqual(json.loads((guardrails.D/'cards.json').read_text()),cards)
  self.assertTrue(all(x['source']==str(guardrails.SOURCE) for x in cards))
 def test_watermarks(self):
  self.assertEqual(self.engine['D02'](['parent','child','complete']),['linked','linked'])
  self.assertEqual(self.engine['D02'](['child']),['pending'])
 def test_positive_permissions_and_expiry(self):
  self.assertEqual(self.engine['A01'](['job','read','ordinary']),'permit')
  self.assertEqual(self.engine['A04']([10,10,13]),'deny')
  self.assertEqual(self.engine['A08']({'source':['source']}),{'source':'remove'})
 def test_no_quoted_write(self):
  for q in ['"cancel job"','explain "cancel job"','never cancel job']:
   self.assertEqual(self.engine['R02'](q),'read')
 def test_delivery_isolation(self):
  self.assertEqual(self.engine['E01']([[1,'a','v1'],[1,'b','v2'],[2,'a','v3']]),{'a':'v1','b':'v2'})
  self.assertEqual(self.engine['E04']([5,[1,2],[]]),'open')
  self.assertEqual(self.engine['E04']([6,[1,2],['issue']]),'open')
  self.assertEqual(self.engine['E06'](['cancel','dispatch']),['cancelled','settled'])
 def test_budgets(self):
  self.assertEqual(self.engine['E07']([1]*50),[4,4])
  self.assertEqual(self.engine['E07']([11]),[0,0])
  self.assertEqual(self.engine['L07']([[True,100,1],[True,101,1],[True,None,1]]),[True,False,False])
 def test_queue_conservation(self):
  for n in range(1,25):
   wait,queued,rejected=self.engine['L08']([[n,1],[n,1]])
   self.assertEqual(wait,0);self.assertEqual(2*n,2*min(2,n)+queued+rejected)
   self.assertLessEqual(queued,3)
 def test_judge_independence(self):
  self.assertFalse(self.engine['L04'](['s1',24,1.0]))
  self.assertEqual(self.engine['L05'](4),1)
if __name__=='__main__':unittest.main()
