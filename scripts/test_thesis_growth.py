import copy
import hashlib
import unittest
from thesis_growth import trajectory, validate


class GrowthTests(unittest.TestCase):
    def setUp(self):
        s = dict(driver='volume', unit='units', source='10K', available='2026-03-01',
                 mechanism='new capacity', counter='cancellations', duration='two years',
                 trigger='zero orders', review='next quarter', rows=trajectory([100,110,120,130],2025))
        t = {k:dict(effect=10) for k in ('constant_delta','constant_rate','duration','margin')}
        t['pairs'] = [dict(driver='volume', lower=dict(shock=-2,effect=-8),upper=dict(shock=2,effect=8))]
        self.g = dict(version='9.4.7',ticker='X',cutoff='2026-04-01',baseYear=2026,horizon=2028,
                      decision='units',decision_sha256=hashlib.sha256(b'units').hexdigest(),
                      status='conditional',series=[s],tests=t)

    def test_equal_burden(self):
        for end in (118,121,125):
            s = self.g['series'][0]
            s['rows'] = trajectory([100,110,end,140],2025)
            validate(self.g, 'X')
            for k in ('mechanism','counter','duration','trigger','review','source'):
                with self.assertRaises(ValueError):
                    validate(dict(self.g,series=[dict(s,**{k:''})]), 'X')

    def test_nonpositive_base(self):
        self.assertIsNone(trajectory([-1,1],2025)[1]['rate'])

    def test_mutations(self):
        for key in ('level','delta','rate','change','year'):
            data = copy.deepcopy(self.g)
            data['series'][0]['rows'][2][key] += 1
            with self.assertRaises(ValueError):
                validate(data,'X')
        for change in (dict(cutoff='2025-01-01'),dict(decision='new'),dict(series=[]),
                       dict(horizon=2029),dict(tests=dict(self.g['tests'],pairs=[]))):
            with self.assertRaises(ValueError):
                validate(dict(self.g,**change),'X')
        self.g['tests']['pairs'][0]['lower']['shock']=-1
        with self.assertRaises(ValueError):
            validate(self.g,'X')
