from datetime import datetime, timezone
import unittest

from tools.collection_history import snapshot, history, ratio


def at(day):
    return datetime.fromisoformat(day + "T12:00:00+00:00")


class CollectionHistoryTests(unittest.TestCase):
    def test_denominators_and_freshness_remain_distinct(self):
        report = {"channels": [{"country_code": "HU"}, {"country_code": "SK"}]}
        logo = {"summary": {"with_logo": 1, "stable_logical_channels": 2},
                "countries": {"HU": {"with_logo": 1, "stable_logical_channels": 1}}}
        health = {"summary": {"playable": 1, "total": 2},
                  "streams": [{"language_code": "HU", "success": True},
                              {"language_code": "SK", "success": False}]}
        epg = {"channels_with_programmes": 2, "playlist_tvg_ids": 2,
               "countries": {"HU": {"channels_with_programmes": 1, "playlist_tvg_ids": 1},
                             "SK": {"channels_with_programmes": 1, "playlist_tvg_ids": 1}}}
        continuity = {"channels": [{"country": "HU", "status": "retained"}]}
        row = snapshot(report, logo, health, epg, continuity, {}, now=at("2026-12-09"))
        self.assertEqual(row["stable_channels"], 2)
        self.assertEqual(row["epg"], {"n": 2, "d": 2})
        self.assertEqual(row["fresh_epg"], {"n": 1, "d": 2})
        self.assertEqual(row["countries"]["SK"]["fresh_epg"], {"n": 0, "d": 1})
        self.assertIsNone(row["countries"]["SK"]["logos"])
        self.assertEqual(row["countries"]["HU"]["streams"], {"n": 1, "d": 1})

    def test_missing_data_is_not_zero(self):
        row = snapshot({"channels": []}, {}, {}, {}, {}, {}, now=at("2026-12-09"))
        for key in ("streams", "epg", "fresh_epg", "logos"):
            self.assertIsNone(row[key])
        self.assertIsNone(ratio(True, 1))
        self.assertIsNone(ratio(2, 1))

    def test_daily_upsert_and_calendar_retention(self):
        previous = {"schema_version": 1, "days": [
            {"date": "2025-12-09"}, {"date": "2025-12-10"},
            {"date": "2026-12-01"}, {"date": "2026-12-09", "stable_channels": 1},
            {"date": "2027-01-01"}, {"date": "invalid"}]}
        result = history({"date": "2026-12-09", "stable_channels": 341}, previous)
        self.assertEqual([x["date"] for x in result["days"]],
                         ["2025-12-10", "2026-12-01", "2026-12-09"])
        self.assertEqual(result["days"][-1]["stable_channels"], 341)
