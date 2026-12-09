import unittest
from datetime import datetime, timezone

from epg.epg_provider_monitor import build_monitor, grab_observations


def now(day, hour=12):
    return datetime(2026, 12, day, hour, tzinfo=timezone.utc)


def monitor(live, *, day=9, hour=12, retained=0, errors=None, previous=None, mapped=2, log=""):
    return build_monitor(
        {"providers": {"provider.test": {"http_errors": errors or {}}}},
        {"providers": {"provider.test": {"mapped": mapped, "live": live, "retained": retained}}},
        log, previous, now=now(day, hour))


class ProviderMonitorTests(unittest.TestCase):
    def test_retained_data_does_not_count_as_live_provider_success(self):
        row = monitor(0, retained=2)["providers"]["provider.test"]
        self.assertEqual(row["current"]["status"], "no_live_data")
        self.assertEqual(row["current"]["retained"], 2)
        self.assertEqual(row["current"]["without_live"], 2)

    def test_same_day_rebuild_replaces_observation_not_streak(self):
        first = monitor(0, hour=10)
        row = monitor(0, hour=11, previous=first)["providers"]["provider.test"]
        self.assertEqual(len(row["history"]), 1)
        self.assertEqual(row["consecutive_observed_days_without_live"], 1)

    def test_three_observed_days_trigger_review_and_recovery_resets_streak(self):
        first = monitor(0, day=7)
        second = monitor(0, day=8, previous=first)
        third = monitor(0, day=9, previous=second)
        self.assertEqual(third["providers"]["provider.test"]["recommendation"],
                         "review_repeated_empty_results_reduce_optional_probes")
        row = monitor(2, day=10, previous=third)["providers"]["provider.test"]
        self.assertTrue(row["recovered_since_previous_observation"])
        self.assertEqual(row["consecutive_observed_days_without_live"], 0)

    def test_access_denial_and_rate_limit_are_distinct(self):
        self.assertEqual(monitor(0, errors={"403": 4})["providers"]["provider.test"]["recommendation"],
                         "respect_access_restriction_review_source")
        self.assertEqual(monitor(0, errors={"429": 4})["providers"]["provider.test"]["recommendation"],
                         "reduce_request_rate_review_retry_after")

    def test_unselected_grab_evidence_and_distinct_channel_counts(self):
        log = "\n".join([
            "[info] [1/3] alternate.test (hu) - A.hu - Dec 9, 2026 (4 programs)",
            "[info] [2/3] alternate.test (hu) - A.hu - Dec 10, 2026 (0 programs)",
            "[info] [3/3] alternate.test (hu) - B.hu - Dec 9, 2026 (0 programs)",
        ])
        grabs = grab_observations(log)["alternate.test"]
        self.assertEqual(grabs, {"requests_reported": 3, "positive_results": 1,
                                 "grabbed_channels": 2, "grabbed_channels_positive": 1})
        row = monitor(2, log=log)["providers"]["alternate.test"]
        self.assertEqual(row["current"]["status"], "grab_data_available")

    def test_absent_provider_not_called_outage(self):
        prior = monitor(0)
        row = build_monitor({}, {}, previous=prior, now=now(10))["providers"]["provider.test"]
        self.assertEqual(row["current"]["status"], "not_observed")
        self.assertEqual(row["consecutive_observed_days_without_live"], 0)

    def test_history_is_bounded_and_future_rows_ignored(self):
        previous = {"providers": {"provider.test": {"history": [
            {"date": f"2026-11-{day:02d}", "status": "no_live_data"} for day in range(1, 31)
        ] + [{"date": "2027-01-01", "status": "healthy"}]}}}
        row = monitor(0, previous=previous)["providers"]["provider.test"]
        self.assertEqual(len(row["history"]), 30)
        self.assertEqual(row["history"][-1]["date"], "2026-12-09")
        self.assertEqual(row["consecutive_observed_days_without_live"], 30)
