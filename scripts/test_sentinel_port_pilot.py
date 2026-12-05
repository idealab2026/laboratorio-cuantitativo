"""Synthetic causality and quality checks, not satellite or investment evidence."""
import io
import json
import unittest
from datetime import datetime, timezone
from unittest.mock import patch

from sentinel_port_pilot import collect_month, measure_pixels

class SentinelPortTests(unittest.TestCase):
    def test_quality_keeps_nodata_and_clouds_in_denominator(self):
        clean = [(2000,1500,1000,5,255)]*9
        good = measure_pixels(clean + [(0,0,0,0,0)])
        self.assertEqual(good['clear_fraction'], .9)
        self.assertEqual(good['valid_land_fraction'], .9)
        self.assertEqual(good['mean_red_minus_green_scaled'], .05)
        bad = measure_pixels(clean[:8] + [(0,0,0,0,0)]*2)
        self.assertEqual(bad['quality'], 'insufficient_clear_land')
        self.assertIsNone(bad['mean_red_minus_green_scaled'])
        for pixels in ([], [(1,2,3,5,True)], [(-1,2,3,5,255)]):
            with self.assertRaises(ValueError):
                measure_pixels(pixels)

    def test_actual_retrieval_date_is_not_forged_to_historical_capture(self):
        now=datetime(2026,12,5,tzinfo=timezone.utc)
        item={'id':'S2A_11ABC_20251020','properties':{'datetime':'2025-10-20T10:00:00Z',
              's2:generation_time':'2025-10-20T15:00:00Z','platform':'Sentinel-2A'},
              'assets':{x:{} for x in ('B04','B03','B02','SCL')}}
        catalog={'type':'FeatureCollection','features':[item],'links':[]}
        requests=[]
        def opener(url,timeout):
            requests.append(url)
            return io.BytesIO(json.dumps(catalog).encode() if len(requests)==1 else b'fake TIFF')
        with patch('sentinel_port_pilot.measure_tiff',return_value={'quality':'research_only'}):
            result=collect_month(2025,10,opener=opener,clock=lambda:now)
        self.assertTrue(result['retrieved_at_utc'].startswith('2026-12-05'))
        self.assertTrue(result['captured_at_utc'].startswith('2025-10-20'))
        self.assertIn('planetarycomputer.microsoft.com',requests[1])
        self.assertEqual(len(result['crop_sha256']),64)

    def test_reject_incomplete_catalogue_and_future_products(self):
        now=datetime(2026,12,5,tzinfo=timezone.utc)
        doc={'type':'FeatureCollection','features':[],'links':[{'rel':'next'}]}
        def opener(url,timeout): return io.BytesIO(json.dumps(doc).encode())
        with self.assertRaisesRegex(ValueError,'pagination'):
            collect_month(2026,10,opener=opener,clock=lambda:now)
        doc['links']=[]
        doc['features']=[{'id':'S2A_11ABC_20261010','properties':{'datetime':'2026-10-10T10:00:00Z',
            's2:generation_time':'2026-12-06T00:00:00Z'},'assets':{x:{} for x in ('B04','B03','B02','SCL')}}]
        result=collect_month(2026,10,opener=opener,clock=lambda:now)
        self.assertEqual(result['quality'],'no_valid_scene')

if __name__ == '__main__':
    unittest.main()
