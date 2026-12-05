"""Synthetic fixtures test temporal validation; they are not satellite observations."""
import unittest
from copy import deepcopy
from unittest.mock import patch
import hashlib
from datetime import date
from satellite_pilot import audit_batch, catalog_dates, point_in_time_series, evaluate_cowc, SCHEMA

def observation(date, available, cars, mask="a"*64, hashval="b"*64):
    return {
        "ticker": "WMT", "store_ref": "STORE_0001",
        "source_sha256": hashval, "parking_mask_sha256": mask,
        "detector_version": "cv-research-v0",
        "captured_at_utc": date, "available_at_utc": available,
        "cars_detected": cars, "parking_capacity": 200,
        "cloud_cover_pct": 0, "local_capture_hour": 13,
    }

class SatellitePilotTests(unittest.TestCase):
    def setUp(self):
        self.doc = {
            "schema": SCHEMA, "strategy": "IL-R001",
            "data_class": "satellite_observations_research_unverified",
            "rights_attestation": "not_confirmed",
            "decision_at_utc": "2026-11-02T00:00:00Z",
            "observations": [],
        }

    def test_empty_batch_cannot_start_competition(self):
        r=audit_batch(self.doc)
        self.assertEqual(r["image_count"],0)
        self.assertEqual(r["comparable_store_pairs"],0)
        self.assertIsNone(r["trading_signal"])
        self.assertIsNone(r["return_pct"])
        self.assertFalse(r["paper_ready"])

    def test_metadata_test_pair_is_not_a_trading_signal(self):
        self.doc["observations"]=[
            observation("2025-10-20T13:00:00Z","2025-10-21T15:00:00Z",100),
            observation("2026-10-20T13:00:00Z","2026-10-22T15:00:00Z",140,hashval="c"*64),
        ]
        r=audit_batch(self.doc)
        self.assertEqual(r["comparable_store_pairs"],1)
        self.assertEqual(r["pairs_by_ticker"]["WMT"],1)
        self.assertFalse(r["paper_ready"])
        self.assertIsNone(r["nav"])

    def test_reject_future_data_delivery_even_if_image_older(self):
        self.doc["observations"]=[
            observation("2026-10-20T13:00:00Z","2026-11-03T12:00:00Z",130)]
        with self.assertRaisesRegex(ValueError,"Lookahead"):
            audit_batch(self.doc)

    def test_cloud_occlusion_different_mask_and_hour_prevent_comparability(self):
        original=observation("2025-10-20T13:00:00Z","2025-10-21T15:00:00Z",120)
        newer=observation("2026-10-20T13:00:00Z","2026-10-21T15:00:00Z",150,hashval="c"*64)
        for key,value in [("cloud_cover_pct",30),("parking_mask_sha256","d"*64),("local_capture_hour",20)]:
            changed=deepcopy(newer)
            changed[key]=value
            self.doc["observations"]=[original,changed]
            self.assertEqual(audit_batch(self.doc)["comparable_store_pairs"],0)

    def test_detector_change_prevents_a_false_year_on_year_pair(self):
        older=observation("2025-10-20T13:00:00Z","2025-10-21T15:00:00Z",100)
        newer=observation("2026-10-20T13:00:00Z","2026-10-21T15:00:00Z",140)
        newer["detector_version"]="cv-research-v1"
        self.doc["observations"]=[older,newer]
        self.assertEqual(audit_batch(self.doc)["comparable_store_pairs"],0)

    def test_same_source_bytes_cannot_be_counted_as_two_annual_images(self):
        older=observation("2025-10-20T13:00:00Z","2025-10-21T15:00:00Z",100)
        newer=observation("2026-10-20T13:00:00Z","2026-10-21T15:00:00Z",140)
        self.doc["observations"]=[older,newer]
        self.assertEqual(audit_batch(self.doc)["comparable_store_pairs"],0)

    def test_exploratory_features_require_three_distinct_stores_and_track_delivery(self):
        obs=[]
        for i,count in enumerate((120,140,160)):
            old=observation("2025-10-20T13:00:00Z","2025-10-21T15:00:00Z",100)
            new=observation("2026-10-20T13:00:00Z",f"2026-10-2{i+1}T15:00:00Z",count,hashval="c"*64)
            old["store_ref"]=new["store_ref"]=f"STORE_{i:04d}"
            obs.extend((old,new))
        self.doc["observations"]=obs[:4]
        partial=audit_batch(self.doc)["research_features"][0]
        self.assertEqual(partial["comparable_stores"],2)
        self.assertIsNone(partial["median_occupancy_change_pp"])
        self.doc["observations"]=obs
        out=audit_batch(self.doc)
        row=out["research_features"][0]
        self.assertEqual(row["median_occupancy_change_pp"],20.0)
        self.assertEqual(row["available_at_utc"],"2026-10-23T15:00:00Z")
        self.assertEqual(row["status"],"exploratory_unverified")
        self.assertIsNone(out["trading_signal"])
        self.assertFalse(out["paper_ready"])

    def test_point_in_time_replays_only_delivered_images_and_stable_lineage(self):
        obs=[]
        for i in range(3):
            a=observation("2025-10-20T13:00:00Z","2025-10-21T15:00:00Z",100)
            b=observation("2026-10-20T13:00:00Z","2026-10-23T15:00:00Z",140,hashval="c"*64)
            a["store_ref"]=b["store_ref"]=f"STORE_{i:04d}"
            obs.extend((a,b))
        self.doc["observations"]=obs
        cutoffs=["2026-10-22T00:00:00Z", "2026-10-24T00:00:00Z"]
        out=point_in_time_series(self.doc,cutoffs)
        self.assertEqual(out["snapshots"][0]["research_features"],[])
        feature=out["snapshots"][1]["research_features"][0]
        self.assertEqual(feature["median_occupancy_change_pp"],20.0)
        self.doc["observations"]=list(reversed(obs))
        self.assertEqual(feature["provenance_sha256"], point_in_time_series(self.doc,cutoffs)["snapshots"][1]["research_features"][0]["provenance_sha256"])
        self.assertIsNone(out["trading_signal"])
        with self.assertRaises(ValueError):
            point_in_time_series(self.doc,list(reversed(cutoffs)))

    def test_reject_duplicates_corrupted_hash_and_impossible_capacity(self):
        item=observation("2026-10-20T13:00:00Z","2026-10-21T15:00:00Z",120)
        for pair in [[item,item], [{**item,"source_sha256":"bad"}],
                     [{**item,"cars_detected":250}]]:
            self.doc["observations"]=pair
            with self.assertRaises(ValueError):
                audit_batch(self.doc)

    def test_no_economic_activity_even_with_declared_internal_rights(self):
        self.doc["rights_attestation"]="documented_internal_research"
        self.doc["observations"]=[observation("2026-10-20T13:00:00Z",
                            "2026-10-21T15:00:00Z",150)]
        r=audit_batch(self.doc)
        self.assertFalse(r["paper_ready"])
        self.assertIsNone(r["trading_signal"])
        self.assertIsNone(r["return_pct"])

class COWCCountEvaluationTests(unittest.TestCase):
    def test_inventory_and_aligned_model_predictions(self):
        truth=b"scene1.png 2\nscene2.png 4\n"
        patcher = patch("satellite_pilot.COWC_TRUTH_SHA256", hashlib.sha256(truth).hexdigest())
        patcher.start()
        self.addCleanup(patcher.stop)
        inventory=evaluate_cowc(truth)
        self.assertEqual(inventory["status"],"no_predictions")
        self.assertIsNone(inventory["metrics"])
        out=evaluate_cowc(truth,{"model_sha256":"a"*64,"counts":{"scene1.png":3,"scene2.png":2}})
        self.assertEqual(out["metrics"]["mean_absolute_error_cars"],1.5)
        self.assertEqual(out["metrics"]["weighted_absolute_error_pct"],50.0)
        self.assertFalse(out["paper_ready"])
        self.assertIsNone(out["trading_signal"])
        for counts in ({"scene1.png":3}, {"scene1.png":3,"scene2.png":True},
                       {"scene1.png":3,"scene2.png":2,"other.png":0}):
            with self.assertRaises(ValueError):
                evaluate_cowc(truth,{"model_sha256":"a"*64,"counts":counts})
        with self.assertRaises(ValueError):
            evaluate_cowc(b"scene1.png 2\nscene1.png 3\n")

class NAIPCoverageTests(unittest.TestCase):
    def test_distinct_flights_and_quarters_are_not_tile_counts(self):
        def tile(day, gsd):
            return {"collection": "naip", "properties": {"datetime": day + "T16:00:00Z", "gsd": gsd}}
        doc = {"type": "FeatureCollection", "links": [], "features": [
            tile("2023-07-22", 0.6), tile("2023-07-22", 0.3),
            tile("2023-08-03", 0.3), tile("2024-08-03", 1.0),
        ]}
        result = catalog_dates(doc, date(2026, 11, 5))
        self.assertEqual(result["submeter_dates"], [
            {"date": "2023-07-22", "best_gsd_m": 0.3}, {"date": "2023-08-03", "best_gsd_m": 0.3}])
        self.assertEqual(result["distinct_submeter_quarters"], 1)
        self.assertEqual(result["largest_gap_days"], 12)

    def test_paginated_catalogue_does_not_appear_complete(self):
        doc = {"type": "FeatureCollection", "links": [{"rel": "next"}], "features": []}
        with self.assertRaisesRegex(ValueError, "Incomplete"):
            catalog_dates(doc, date(2026, 11, 5))


if __name__=="__main__":
    unittest.main()
