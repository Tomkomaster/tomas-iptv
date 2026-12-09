import unittest
from datetime import datetime, timezone
from tools.collection_activity import snapshot, compare


NOW = datetime(2026, 12, 9, 18, tzinfo=timezone.utc)
ID = "Demo.sk"
KEY = "SK:id:demo.sk"


def row(**overrides):
    return {"key": KEY, "name": "Demo", "country_code": "SK",
            "tvg_id": ID, "logo": "", **overrides}


def observed(*, success=True, epg="live", logo=""):
    return snapshot({"channels": [row(logo=logo)]},
                    {"streams": [{"language_code": "SK", "tvg_id": ID,
                                  "success": success, "actionable_failure": not success}]},
                    {"channels": [{"country": "SK", "tvg_id": ID, "status": epg}]})


class ActivityTests(unittest.TestCase):
    def test_initial_baseline_does_not_invent_additions(self):
        result = compare(observed(), {}, now=NOW)
        self.assertFalse(result["baseline_available"])
        self.assertEqual(result["events"], [])

    def test_recovery_epg_and_logo_addition(self):
        before = compare(observed(success=False, epg="no_unexpired_programmes"), {}, now=NOW)
        after = compare(observed(logo="present"), before, now=NOW)
        self.assertEqual({e["kind"] for e in after["events"]},
                         {"stream_recovered", "epg_available", "logo_added"})
        self.assertEqual(compare(observed(logo="present"), after, now=NOW)["new_event_count"], 0)

    def test_added_removed_and_loss(self):
        before = compare(observed(logo="present"), {}, now=NOW)
        after = compare(observed(success=False, epg="no_unexpired_programmes"), before, now=NOW)
        self.assertEqual({e["kind"] for e in after["events"]},
                         {"stream_degraded", "epg_lost", "logo_removed"})
        removed = compare({}, after, now=NOW)
        self.assertEqual(removed["new_event_count"], 1)
        self.assertIn("channel_removed", {e["kind"] for e in removed["events"]})
        self.assertEqual(compare(observed(), removed, now=NOW)["new_event_count"], 1)

    def test_unknown_health_or_epg_does_not_signal_loss(self):
        before = compare(observed(), {}, now=NOW)
        after = compare(snapshot({"channels": [row()]}, {}, {}), before, now=NOW)
        self.assertEqual(after["new_event_count"], 0)

    def test_collision_and_cross_country_evidence_excluded(self):
        report = {"channels": [row(), row(key="SK:name:other")]}
        health = {"streams": [{"language_code": "SK", "tvg_id": ID, "success": True}]}
        result = snapshot(report, health, {})
        self.assertEqual(result[KEY]["stream"], "unknown")
        result = snapshot({"channels": [row()]}, {"streams": [
            {"language_code": "HU", "tvg_id": ID, "success": True}]}, {})
        self.assertEqual(result[KEY]["stream"], "unknown")

    def test_expired_events_are_removed(self):
        before = compare(observed(), {}, now=NOW)
        before["events"] = [{"at": "2026-01-01T00:00:00+00:00",
                             "key": KEY, "kind": "channel_added"}]
        self.assertEqual(compare(observed(), before, now=NOW)["events"], [])
