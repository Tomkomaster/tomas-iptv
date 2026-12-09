import unittest

from tools.stream_recovery import recovery_report


def audit(url, *, country="CZ", tvg_id="Demo.cz", decision="Verified",
          stable=False, current=True, excluded=False, channel="Demo"):
    return {"stream_url": url, "channel": channel, "tvg_id": tvg_id,
            "playlist_country_code": country, "decision": decision,
            "in_playlist": current, "in_stable_playlist": stable,
            "exclude_from_playlist": excluded}


def failure(url, streak=3, **kwargs):
    return {"stream_url": url, "channel": "Demo", "tvg_id": "Demo.cz",
            "actionable_failure": True, "success": False,
            "consecutive_failures": streak, **kwargs}


class StreamRecoveryTests(unittest.TestCase):
    def test_exact_identity_and_current_eligible_alternatives_only(self):
        main = "https://a.example/live"
        backup = "https://b.example/live"
        review = "https://c.example/live"
        rows = [audit(main, stable=True), audit(backup),
                audit(review, decision="Needs review"),
                audit("https://d.example/live", country="SK"),
                audit("https://e.example/live", tvg_id="Different.cz"),
                audit("https://f.example/live", decision="Rejected"),
                audit("https://g.example/live", excluded=True),
                audit("https://h.example/live", current=False)]
        report = recovery_report(rows, {"streams": [failure(main)]},
                                 {"streams": [{"stream_url": backup, "usable_evidence": True, "success": True}]})
        self.assertEqual(report["summary"]["manual_retests"], 1)
        item = report["queue"][0]
        self.assertEqual(item["verified_alternatives"], 1)
        self.assertEqual(item["review_alternatives"], 1)
        self.assertTrue(item["alternatives"][0]["same_build_playable"])
        self.assertEqual(item["alternatives"][0]["stream_url"], backup)
        self.assertTrue(report["advisory_only"])

    def test_no_guessing_from_name_only(self):
        main = "https://a.example/live"
        rows = [audit(main, tvg_id="", stable=True), audit("https://b.example/live", tvg_id="")]
        report = recovery_report(rows, {"streams": [failure(main)]}, {})
        self.assertFalse(report["queue"][0]["identity_confirmed"])
        self.assertEqual(report["queue"][0]["alternatives"], [])

    def test_non_actionable_and_recovery_counts(self):
        main = "https://a.example/live"
        health = {"streams": [{"stream_url": main, "success": False, "actionable_failure": False},
                               {"success": True, "quality": {"height": 720},
                                "recovered_since_previous_check": True}]}
        report = recovery_report([], health, {})
        self.assertEqual(report["queue"], [])
        self.assertEqual(report["summary"]["manifest_quality_available"], 1)
        self.assertEqual(report["summary"]["recovered_since_previous_check"], 1)

    def test_access_denial_not_classified_as_permanent_outage(self):
        url = "https://a.example/live"
        report = recovery_report([], {"streams": [failure(url, 4, http_status=403)]}, {})
        self.assertEqual(report["queue"][0]["classification"], "access_or_rate_limit")
        self.assertIn("do not bypass", report["queue"][0]["action"])

    def test_prima_history_separate_from_exact_id(self):
        rows = [audit("https://a.example/live", channel="Prima Cool", tvg_id="PrimaCool.cz"),
                audit("https://b.example/live", channel="Prima Cool", tvg_id="", current=False)]
        report = recovery_report(rows, {}, {})
        self.assertEqual([x["identity"] for x in report["prima_cool"]], ["exact", "name_only"])
