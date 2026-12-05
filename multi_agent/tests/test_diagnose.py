"""Synthetic inputs verify ablation causality, not any investment return."""
import copy
import unittest
from multi_agent.diagnose import diagnose
from multi_agent.run import committee

class DebateAblationTests(unittest.TestCase):
    def setUp(self):
        days=['2026-11-27','2026-11-30','2026-12-01','2026-12-02','2026-12-03','2026-12-04']
        self.frames=[]
        for i,day in enumerate(days):
            self.frames.append((day,{'base':{'session':day},'effective_sha256':str(i)*64,
                'view_sha256':str(i+1)*64,'last_captured_at_utc':'2026-12-05T10:00:00+00:00',
                'bars':{'SPY':{'close':100-i,'volume':1000000},
                        'AAPL':{'close':100+i,'volume':1000000}}}))
        base=committee(self.frames)
        self.decision={'session':days[-1],'issued_at_utc':'2026-12-05T11:00:00+00:00',
            'source_sha256':'5'*64,'targets':base['targets'],'reason':base['reason']}

    def test_market_veto_explains_cash_without_emitting_a_signal(self):
        result=diagnose(self.frames,self.decision)
        self.assertEqual(result['recorded_targets'],[])
        self.assertEqual(result['variant_targets']['without_market_veto'],['AAPL'])
        self.assertIsNone(result['trading_signal'])
        self.assertIsNone(result['performance'])

    def test_rejects_late_source_and_changed_close_identity(self):
        frames=copy.deepcopy(self.frames)
        frames[0][1]['last_captured_at_utc']='2026-12-05T12:00:00+00:00'
        with self.assertRaisesRegex(ValueError,'not available'):
            diagnose(frames,self.decision)
        bad={**self.decision,'source_sha256':'a'*64}
        with self.assertRaisesRegex(ValueError,'source identity'):
            diagnose(self.frames,bad)

    def test_new_sealed_lookback_requires_exact_views(self):
        sealed = [{"session": day, "effective_sha256": src["effective_sha256"],
                   "view_sha256": src["view_sha256"], "available_at_utc": src["last_captured_at_utc"]}
                  for day, src in self.frames]
        decision = {**self.decision, "source_views": sealed}
        diagnose(self.frames, decision)
        changed = copy.deepcopy(self.frames)
        changed[0][1]["view_sha256"] = "f" * 64
        with self.assertRaisesRegex(ValueError, "lookback view evidence differs"):
            diagnose(changed, decision)

    def test_rejects_nonconsecutive_or_nonmatching_decision(self):
        frames=copy.deepcopy(self.frames)
        frames[1]=('2026-11-26',{**frames[1][1],'base':{'session':'2026-11-26'}})
        with self.assertRaises(ValueError):
            diagnose(frames,self.decision)
        bad={**self.decision,'targets':['AAPL']}
        with self.assertRaisesRegex(ValueError,'does not match'):
            diagnose(self.frames,bad)

if __name__ == '__main__':
    unittest.main()
