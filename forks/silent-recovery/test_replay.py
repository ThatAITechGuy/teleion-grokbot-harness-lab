import unittest
from replay import Event,fixture,replay
class ReplayTests(unittest.TestCase):
    def test_local_denial(self):
        r=replay(fixture(),'scoped')
        self.assertEqual((r['payer_denials'],r['unique_deliveries'],r['missed_ready']),(1,4,0))
    def test_overbroad_pause(self):
        self.assertEqual(replay(fixture(),'global')['missed_ready'],1)
    def test_duplicate(self):
        self.assertEqual(replay(fixture(),'independent')['duplicate_delivery'],1)
        self.assertEqual(replay(fixture(),'scoped')['trace'][9]['decision'],'suppressed_duplicate')
    def test_unverified_signal(self):
        self.assertEqual(replay(fixture(),'scoped')['trace'][5]['decision'],'defer')
    def test_rate_limit_local(self):
        r=replay(fixture(),'scoped')['trace']
        self.assertEqual([x['decision'] for x in r[11:]],['defer','delivered','no_receipt','delivered'])
    def test_interrupt(self):
        r=replay(fixture(),'scoped')['trace']
        self.assertEqual([x['decision'] for x in r[7:9]],['interrupt','delivered'])
    def test_unsorted_or_unknown(self):
        with self.assertRaises(ValueError):replay(fixture()[::-1],'scoped')
        with self.assertRaises(ValueError):replay([Event(1,'a','q','unknown')],'scoped')
        with self.assertRaises(ValueError):replay([],'typo')
    def test_inconsistent_receipts(self):
        with self.assertRaises(ValueError):replay([Event(0,'a','q','interrupt',True)],'scoped')
        with self.assertRaises(ValueError):replay([Event(0,'a','q','reported_complete','false')],'scoped')
    def test_recovery_confirmed_for_other_account(self):
        ev=[Event(0,'red','j','payer_empty'),Event(1,'blue','-','capacity_confirmed'),
            Event(2,'red','j','reported_complete',True)]
        self.assertEqual(replay(ev,'scoped')['missed_ready'],1)
    def test_silent_recovery_cost(self):
        ev=[Event(0,'red','j','payer_empty'),Event(3,'red','j','reported_complete',True)]
        self.assertEqual(replay(ev,'independent')['unique_deliveries'],1)
        self.assertEqual(replay(ev,'scoped')['unique_deliveries'],0)
    def test_empty(self):
        self.assertEqual(replay([],'scoped')['attempts'],0)
if __name__=='__main__':unittest.main()
