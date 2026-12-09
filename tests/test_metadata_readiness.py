import unittest
from tools.metadata_readiness import metadata_inventory


class MetadataReadinessTests(unittest.TestCase):
    def test_inventory_distinguishes_mapping_and_actual_programmes(self):
        report = {"channels": [
            {"country_code": "HU", "name": "No ID"},
            {"country_code": "HU", "name": "Unmapped", "tvg_id": "One.hu"},
            {"country_code": "HU", "name": "Empty", "tvg_id": "Two.hu"},
            {"country_code": "HU", "name": "Ready", "tvg_id": "Three.hu",
             "logo": "https://example.test/logo.png", "logo_quality": "Canonical"},
        ]}
        coverage = {"matched": [{"tvg_id": "Two.hu"}, {"tvg_id": "Three.hu"}]}
        health = {"mapped_without_programmes": [{"tvg_id": "Two.hu"}]}
        result = metadata_inventory(report, coverage, health)
        self.assertEqual(result["summary"], {"channels": 4, "missing_id": 1,
            "missing_logo": 3, "unmapped": 1, "mapped_empty": 1,
            "programmes_present": 1, "with_logo": 1})

    def test_name_based_id_leads_remain_advisory_and_country_scoped(self):
        report = {"channels": [{"country_code": "SK", "name": "Demo"}],
                  "audit": {"channels": [
                      {"playlist_country_code": "SK", "channel": "Demo", "tvg_id": "Demo.sk"},
                      {"playlist_country_code": "CZ", "channel": "Demo", "tvg_id": "Demo.cz"},
                  ]}}
        result = metadata_inventory(report)
        row = result["channels"][0]
        self.assertEqual(row["historical_id_candidates"], ["Demo.sk"])
        self.assertEqual(row["tvg_id"], "")
        self.assertEqual(row["epg_status"], "missing_id")
        self.assertTrue(result["advisory_only"])

    def test_missing_epg_evidence_not_reported_as_unmapped(self):
        report = {"channels": [{"country_code": "SK", "name": "Demo", "tvg_id": "Demo.sk"}]}
        result = metadata_inventory(report)
        self.assertEqual(result["channels"][0]["epg_status"], "not_assessed")
        self.assertFalse(result["epg_assessed"])
