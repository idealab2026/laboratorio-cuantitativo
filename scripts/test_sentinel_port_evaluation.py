import copy
import unittest
from sentinel_port_evaluation import evaluate
from sentinel_port_pilot import BBOX, ROI, WIDTH, HEIGHT

class FrozenSentinelEvaluationTests(unittest.TestCase):
    def setUp(self):
        self.s={'schema':'idealab_sentinel_port_research_v1','bbox':list(BBOX),'grid':[WIDTH,HEIGHT],
                'roi_pixels':list(ROI),'trading_signal':None,'historical_availability_verified':False,'months':[]}
        self.t={'monthly_total_teu':{}}
        for year in (2022,2023,2024):
            for month in range(1,13):
                key=f'{year}-{month:02d}'; x=(year-2022)*12+month
                self.s['months'].append({'month':key,'measure':{'quality':'research_only','mean_red_minus_green_scaled':x/1000}})
                self.t['monthly_total_teu'][key]=100000+1000*x

    def test_walk_forward_never_uses_adjacent_unpublished_target(self):
        out=evaluate(self.s,self.t)
        self.assertEqual(len(out['months']),12)
        self.assertEqual(out['months'][0]['training_months'],23)
        self.assertAlmostEqual(out['colour_mae_teu'],0)
        self.assertFalse(out['independent_holdout'])
        self.assertIsNone(out['trading_signal'])
        self.assertFalse(out['paper_ready'])

    def test_requires_full_evaluation_and_exact_region(self):
        missing=copy.deepcopy(self.s);missing['months']=[r for r in missing['months'] if r['month']!='2024-07']
        with self.assertRaisesRegex(ValueError,'Missing fixed'):
            evaluate(missing,self.t)
        altered=copy.deepcopy(self.s);altered['roi_pixels'][0]=2
        with self.assertRaisesRegex(ValueError,'Unrecognized'):
            evaluate(altered,self.t)

if __name__=='__main__': unittest.main()
