import csv
import tempfile
import unittest
from pathlib import Path

from epg.epg_prepare import load_provider_channels
from iptv.source_loader import parse_entries

ROOT = Path(__file__).resolve().parents[1]
REFERENCE = ROOT / "data/reference/iptv-org"


def rows(filename):
    with (REFERENCE / filename).open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


class IptvOrgReferenceTests(unittest.TestCase):
    def test_reference_integrity(self):
        channels = rows("channels.csv")
        ids = {row["id"] for row in channels}
        self.assertEqual(len(ids), len(channels))
        self.assertTrue(all(row["is_nsfw"] != "TRUE" and not row["closed"]
                            and not row["replaced_by"] for row in channels))
        for row in rows("feeds.csv"):
            self.assertIn(row["channel"], ids)
        for row in rows("logos.csv"):
            self.assertIn(row["channel"], ids)
            self.assertEqual(row["in_use"], "TRUE")
            self.assertTrue(row["url"].startswith("https://"))
        queue = rows("research_queue.csv")
        self.assertEqual(len(queue), len({(r["country"], r["database_id"]) for r in queue}))
        for row in queue:
            self.assertIn(row["database_id"], ids)
            self.assertTrue(row["website"].startswith(("https://", "http://")))
            self.assertNotIn("stream_url", row)

    def test_snapshot_change_ledgers_contain_real_catalog_metadata(self):
        feeds = {(row["channel"], row["id"]) for row in rows("feeds.csv")}
        logos = {(row["channel"], row["url"]) for row in rows("logos.csv")}
        for row in rows("identifier_changes.csv"):
            channel, feed = row["tvg_id"].split("@", 1)
            self.assertIn((channel, feed), feeds)
        for row in rows("logo_fallback_changes.csv"):
            self.assertIn((row["tvg_id"].split("@")[0], row["logo"]), logos)

    def test_tv_doktor_and_park_epg_use_exact_ids(self):
        # Minimal copy of the three matching rows in the pinned provider file.
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            site = root / "sites/horizon.tv"
            site.mkdir(parents=True)
            (site / "horizon.tv.channels.xml").write_text(
                '<channels>'
                '<channel site="horizon.tv" site_id="10070" lang="sk" xmltv_id="ParkTV.sk@SD">Park TV HD</channel>'
                '<channel site="horizon.tv" site_id="10204" lang="sk" xmltv_id="">TV Doktor HD</channel>'
                '<channel site="horizon.tv" site_id="10014" lang="sk" xmltv_id="Folklorika.sk@SD">Folklorika HD</channel>'
                '</channels>', encoding="utf-8")
            exact, _, _ = load_provider_channels(root, ["horizon.tv"],
                                                  ROOT / "data/epg_site_overrides")
            self.assertEqual(exact["tvdoktor.sk@sd"]["site_id"], "10204")
            self.assertEqual(exact["parktv.sk@sd"]["site_id"], "10070")


if __name__ == "__main__":
    unittest.main()
