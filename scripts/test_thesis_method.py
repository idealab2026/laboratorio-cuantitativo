"""The method lock must be active in the public G02, calculation and delivery paths."""
import json
import unittest
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory

from thesis_contract import schema_digest
from thesis_sector import ROOT, calculate, document, edition, inputs, read
from thesis_method import validate_results

CASE = ROOT / 'research/pltr/2026-12-30-metodo'


class MethodGate(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        raw = read(CASE/'calculos.json')
        cls.data = {key:raw[key] for key in ('sector','growth')}
        cls.record = read(CASE/'entrega.json')['record']
        cls.html = (CASE/'index.html').read_text(encoding='utf-8')

    def test_baseline(self):
        sector = calculate(self.data, 'PLTR', self.record)
        plan = sector['plan']
        self.assertEqual(inputs(plan,'PLTR',plan['asOf'],plan['horizon']),sector['plan_sha256'])
        self.assertEqual(document(sector,self.html), schema_digest(sector))
        choice = validate_results(sector,self.record)
        prices = sorted(m['price'] for m in sector['methodResult']['methods'].values())
        self.assertGreater(choice['price'],min(prices))
        self.assertEqual(len(prices),3)
        self.assertAlmostEqual(self.record['baseCagr'],100*choice['cagr'])

    def test_prior_choice_and_real_outside_coverage(self):
        for f in (
            lambda p: p.pop('methodReview'),
            lambda p: p['methodReview'].update(choice='Siempre el menor'),
            lambda p: p['methodReview'].update(selected='minimum'),
            lambda p: p['methodReview'].update(targetReturn=.15),
            lambda p: p['methodReview']['methods']['dcf'].pop('weakness'),
            lambda p: p['methodReview']['methods'].pop('market'),
            lambda p: p['methodReview'].pop('invalidate'),
            lambda p: p['methodReview'].update(coverage='limited'),
            lambda p: p['sources']['P1'].update(available='2027-01-01'),
            lambda p: p['methodReview']['observations'][0].update(count=1),
            lambda p: p['methodReview']['observations'][-1].update(action='use'),
            lambda p: p['methodReview']['observations'].pop(2),
            lambda p: p['methodReview']['observations'].append(p['methodReview']['observations'][0]),
            lambda p: [x.update(kind='proxy') for x in p['methodReview']['observations'] if x['kind']=='independent'],
        ):
            plan = deepcopy(self.data['sector']['plan'])
            f(plan)
            with self.subTest(line=f.__code__.co_firstlineno), self.assertRaises((ValueError, KeyError)):
                inputs(plan,'PLTR',plan['asOf'],plan['horizon'])

    def test_methods_share_operations_but_not_necessarily_share_count(self):
        for f in (
            lambda z: z.pop('methodResult'),
            lambda z: z['plan']['methodReview'].update(selected='market'),
            lambda z: z['methodResult'].update(selected='market'),
            lambda z: z['methodResult']['methods']['dcf'].update(price=235),
            lambda z: z['methodResult']['methods']['market'].update(shares=z['methodResult']['methods']['dcf']['shares']),
            lambda z: z['methodResult']['methods'].pop('additive'),
            lambda z: z['methodResult']['comparisons'][0].update(difference=1),
            lambda z: z['methodResult']['comparisons'][2].pop('incompatible'),
            lambda z: z['methodResult']['comparisons'].pop(),
            lambda z: z['methodResult'].update(premium=0),
            lambda z: z['methodResult'].update(externalPrice=235),
            lambda z: z['methodResult']['stress']['lower'].update(price=230),
            lambda z: z['methodResult']['scenarios']['external']['rows'][7].update(funds=1),
            lambda z: z['methodResult']['scenarios']['discountUp']['rows'][1].update(sales=42),
            lambda z: z['methodResult']['scenarios']['ref'].update(weight=.2),
        ):
            sector = deepcopy(self.data['sector'])
            f(sector)
            with self.subTest(line=f.__code__.co_firstlineno), self.assertRaises((ValueError,KeyError)):
                validate_results(sector,self.record)

    def test_tracking_and_export(self):
        for key,value in [('baseCagr',2.84),('priceFor15',100),('baseTarget',235),
                          ('currency','EUR'),('valuationStatus','Pronóstico')]:
            with self.subTest(key=key), self.assertRaises(ValueError):
                calculate(self.data,'PLTR',dict(self.record,**{key:value}))

    def test_visible_in_reader(self):
        for position in ('source-0','choice','invalidate','dcf','market-rate','additive','external','selected','return'):
            token = 'data-method="'+position+'"'
            self.assertIn(token,self.html)
            with self.subTest(position=position), self.assertRaisesRegex(ValueError,'contraste oculto'):
                document(self.data['sector'],self.html.replace(token,token+' hidden="hidden"'))

    def test_receipt_bound_to_selection(self):
        with TemporaryDirectory() as work:
            for field in ('plan','result','sources','sheet','G02','G05'):
                seal = read(CASE/'validacion.json')
                seal['method_review'].pop(field)
                receipt = Path(work)/'validacion.json'
                receipt.write_text(json.dumps(seal),encoding='utf-8')
                with self.subTest(field=field), self.assertRaises((ValueError,KeyError)):
                    edition(ROOT,'PLTR',receipt,CASE,self.html,self.record)
