import unittest
import xml.etree.ElementTree as ET
from datetime import datetime, timezone

from epg.epg_continuity import continuity


NOW = datetime(2026, 12, 9, 15, tzinfo=timezone.utc)
ID = "Example.hu"


def guide(*intervals):
    root = ET.Element("tv")
    ET.SubElement(root, "channel", {"id": ID})
    for start, stop, title in intervals:
        p = ET.SubElement(root, "programme", {"channel": ID, "start": start, "stop": stop})
        ET.SubElement(p, "title").text = title
    return root


def coverage(provider="source.test", method="exact", country="HU"):
    return {"matched": [{"tvg_id": ID, "provider": provider,
                         "provider_xmltv_id": "original", "match_type": method,
                         "fresh_programmes": 0}],
            "tvg_id_countries": {ID: country}}


FUTURE = ("20261209160000 +0000", "20261209170000 +0000", "Future")
PAST = ("20261209090000 +0000", "20261209100000 +0000", "Expired")
ACTIVE = ("20261209140000 +0000", "20261209160000 +0000", "Active")


class ContinuityTests(unittest.TestCase):
    def test_only_unexpired_intervals_are_retained(self):
        current, current_coverage = guide(PAST), coverage()
        result = continuity(current, current_coverage, [ID],
                            guide(PAST, ACTIVE, FUTURE), coverage(), now=NOW)
        self.assertEqual(result["summary"]["retained"], 1)
        self.assertEqual([p.findtext("title") for p in current.findall("programme")],
                         ["Active", "Future"])
        self.assertEqual(current_coverage["matched"][0]["fresh_programmes"], 2)

    def test_current_usable_guide_always_wins(self):
        current = guide(ACTIVE)
        result = continuity(current, coverage(), [ID], guide(FUTURE), coverage(), now=NOW)
        self.assertEqual(result["summary"]["live"], 1)
        self.assertEqual(current.findall("programme")[0].findtext("title"), "Active")

    def test_changed_provider_country_or_untrusted_mapping_prevents_restore(self):
        for old in (coverage(provider="other.test"), coverage(country="SK"),
                    coverage(method="external_unique_name")):
            current = guide()
            result = continuity(current, coverage(), [ID], guide(FUTURE), old, now=NOW)
            self.assertEqual(result["summary"]["retained"], 0)
            self.assertEqual(current.findall("programme"), [])

    def test_overlapping_or_duplicate_previous_intervals_are_rejected(self):
        for old in (guide(FUTURE, FUTURE), guide(ACTIVE, (
                "20261209150000 +0000", "20261209180000 +0000", "Overlapping"))):
            current = guide()
            result = continuity(current, coverage(), [ID], old, coverage(), now=NOW)
            self.assertEqual(result["summary"]["retained"], 0)

    def test_expired_missing_timezone_and_removed_ids_are_not_restored(self):
        old = guide(PAST, ("20261209160000", "20261209170000", "No timezone"))
        current = guide()
        result = continuity(current, coverage(), [ID], old, coverage(), now=NOW)
        self.assertEqual(result["summary"]["retained"], 0)
        result = continuity(current, coverage(), [], guide(FUTURE), coverage(), now=NOW)
        self.assertEqual(result["summary"]["retained"], 0)

    def test_absent_previous_snapshot_still_reports_freshness(self):
        current = guide(PAST)
        result = continuity(current, coverage(), [ID], None, {}, now=NOW)
        self.assertEqual(result["providers"]["source.test"]["without_unexpired"], 1)
        self.assertEqual(result["channels"][0]["expired_or_invalid_current"], 1)
