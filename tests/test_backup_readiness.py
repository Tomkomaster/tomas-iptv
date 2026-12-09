import unittest

from tools.backup_readiness import backup_inventory


def row(url, *, country="CZ", tvg_id="Demo.cz", decision="Verified",
        stable=False, current=True, excluded=False):
    return {"stream_url": url, "channel": "Demo", "tvg_id": tvg_id,
            "playlist_country_code": country, "decision": decision,
            "in_playlist": current, "in_stable_playlist": stable,
            "exclude_from_playlist": excluded}


class BackupReadinessTests(unittest.TestCase):
    def test_verified_alternative_and_probe_require_exact_identity(self):
        main = "https://a.example/live"
        backup = "https://b.example/live"
        rows = [row(main, stable=True), row(backup)]
        probe = {"stream_url": backup, "country_code": "SK", "tvg_id": "Demo.cz",
                 "decision": "Verified", "success": True, "usable_evidence": True}
        result = backup_inventory(rows, {}, {"streams": [probe]})
        item = result["inventory"][0]
        self.assertEqual(item["state"], "verified_different_hostname")
        self.assertEqual(item["playable_verified_alternatives"], 0)
        probe["country_code"] = "CZ"
        result = backup_inventory(rows, {}, {"streams": [probe]})
        self.assertEqual(result["summary"]["with_playable_verified_alternative"], 1)

    def test_review_candidates_only_for_channels_without_verified_backup(self):
        main = "https://a.example/live"
        candidate = "https://b.example/live"
        rows = [row(main, stable=True), row(candidate, decision="Needs review")]
        result = backup_inventory(rows, {"streams": [{"stream_url": main,
            "actionable_failure": True, "manual_retest_recommended": True}]}, {})
        self.assertEqual(result["inventory"][0]["state"], "needs_candidate_testing")
        self.assertEqual(len(result["candidate_tests"]), 1)
        self.assertTrue(result["candidate_tests"][0]["manual_retest"])
        self.assertTrue(result["advisory_only"])
        rows.append(row("https://c.example/live"))
        self.assertEqual(backup_inventory(rows, {}, {})["candidate_tests"], [])

    def test_conflicting_current_url_not_counted(self):
        main = "https://a.example/live"
        candidate = "https://b.example/live"
        rows = [row(main, stable=True), row(candidate),
                row(candidate, decision="Rejected", excluded=True)]
        result = backup_inventory(rows, {}, {})
        self.assertEqual(result["inventory"][0]["state"], "no_current_alternative")
        self.assertEqual(result["summary"]["with_verified_alternative"], 0)

    def test_missing_id_is_not_guessed(self):
        rows = [row("https://a.example/live", stable=True, tvg_id=""),
                row("https://b.example/live", tvg_id="")]
        self.assertEqual(backup_inventory(rows, {}, {})["inventory"][0]["state"], "identity_review")

    def test_same_host_not_counted_as_diverse(self):
        rows = [row("https://a.example/one", stable=True), row("https://a.example/two")]
        result = backup_inventory(rows, {}, {})
        self.assertEqual(result["inventory"][0]["state"], "verified_same_hostname")
        self.assertEqual(result["summary"]["with_different_hostname_verified"], 0)
