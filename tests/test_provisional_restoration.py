import copy
import unittest

from iptv.stable_selection import select_stable_playlist_candidates, PROVISIONAL_RESTORATION_NOTE
from iptv.feed_selection import make_test_playlist_candidates
from iptv.language_routing import route_candidates_to_verified_countries

OLD = "http://former.example.test/live/channel.m3u8"
NEW = "http://replacement.example.test/live/channel.m3u8"
ID = "Example.hu@SD"
COUNTRY = "HU"

def entry(url=NEW, tvg_id=ID, country=COUNTRY, flags=None):
    return {"url": url, "tvg_id": tvg_id, "country_code": country,
            "channel_name": "Example TV", "source_flags": flags or []}

def row(url, decision, vlc="not_tested", samsung="not_tested", **kw):
    return {"stream_url": url, "decision": decision, "vlc": vlc, "samsung": samsung,
            "tvg_id": ID, "playlist_country_code": COUNTRY,
            "output_country_code": COUNTRY, "in_playlist": url != OLD,
            "exclude_from_playlist": False, **kw}

def inputs():
    cfg = {"country_outputs": {"HU": "public/hu.m3u"},
           "stable_playlist": {"allowed_decisions": ["Verified", "TV verified"],
                                "provisional_restorations": {"feeds": [{
                                    "channel": "Example TV", "stream_url": NEW,
                                    "previous_stream_url": OLD, "tvg_id": ID,
                                    "previous_tvg_id": ID, "playlist_country_code": COUNTRY}]}}}
    return cfg, [row(NEW, "Needs review"), row(OLD, "Verified", "works", "works")]

def select(entries, rows, cfg):
    return select_stable_playlist_candidates(
        entries, rows, cfg, make_test_candidates=make_test_playlist_candidates,
        route_candidates=route_candidates_to_verified_countries,
        build_quality_context=lambda _: {},
        score_quality=lambda e, *_a, **_kw: {"score": 999 if e["url"] == NEW else 0})

class ProvisionalRestorationTests(unittest.TestCase):
    def test_owner_approved_exact_stream_restored_without_claiming_retest(self):
        cfg, rows = inputs()
        old_row = copy.deepcopy(rows[1])
        selected, excluded = select([entry()], rows, cfg)
        self.assertEqual(len(selected), 1)
        self.assertEqual(excluded, [])
        self.assertEqual(selected[0]["_decision"], "Needs review")
        self.assertTrue(selected[0]["_provisional_restoration"])
        self.assertIn(PROVISIONAL_RESTORATION_NOTE, rows[0]["reason"])
        self.assertEqual(rows[0]["samsung"], "not_tested")
        self.assertEqual(rows[1], old_row)

    def test_only_exact_allowlisted_url_identity_country_and_verified_history(self):
        scenarios = ("no_allowlist", "new_url", "new_id", "new_country",
                     "old_missing", "old_unverified", "old_excluded", "old_unverified_tv",
                     "conflicting_previous_id", "changed_path")
        for scenario in scenarios:
            with self.subTest(scenario=scenario):
                cfg, rows = inputs()
                e = entry()
                f = cfg["stable_playlist"]["provisional_restorations"]["feeds"][0]
                if scenario == "no_allowlist": del cfg["stable_playlist"]["provisional_restorations"]
                elif scenario == "new_url": e["url"] += "?other=1"
                elif scenario == "new_id": e["tvg_id"] = "Different.hu"
                elif scenario == "new_country": e["country_code"] = "SK"
                elif scenario == "old_missing": rows.pop()
                elif scenario == "old_unverified": rows[1]["decision"] = "Needs review"
                elif scenario == "old_excluded": rows[1]["exclude_from_playlist"] = True
                elif scenario == "old_unverified_tv": rows[1]["samsung"] = "not_tested"
                elif scenario == "conflicting_previous_id":
                    f["previous_tvg_id"] = rows[1]["tvg_id"] = "Other.hu"
                elif scenario == "changed_path":
                    f["previous_stream_url"] = rows[1]["stream_url"] = OLD.replace("channel", "other")
                selected, _ = select([e], rows, cfg)
                self.assertEqual(selected, [])

    def test_prior_blank_identifier_can_be_explicitly_reviewed(self):
        cfg, rows = inputs()
        cfg["stable_playlist"]["provisional_restorations"]["feeds"][0]["previous_tvg_id"] = ""
        rows[1]["tvg_id"] = ""
        self.assertEqual(len(select([entry()], rows, cfg)[0]), 1)

    def test_failures_explicit_exclusion_and_block_flags_win_over_exception(self):
        for scenario in ("rejected", "pc_only", "vlc_error", "tv_error", "excluded", "offline"):
            with self.subTest(scenario=scenario):
                cfg, rows = inputs()
                e = entry()
                if scenario == "rejected": rows[0]["decision"] = "Rejected"
                elif scenario == "pc_only": rows[0]["decision"] = "PC only"
                elif scenario == "vlc_error": rows[0]["vlc"] = "mrl_error"
                elif scenario == "tv_error": rows[0]["samsung"] = "format_error"
                elif scenario == "excluded": rows[0]["exclude_from_playlist"] = True
                elif scenario == "offline": e["source_flags"] = ["Offline"]
                self.assertEqual(select([e], rows, cfg)[0], [])

    def test_real_verified_alternative_takes_precedence(self):
        cfg, rows = inputs()
        other = "https://official.example.test/other.m3u8"
        rows.append(row(other, "Verified", "works", "works"))
        picked, _ = select([entry(), entry(other)], rows, cfg)
        self.assertEqual([x["url"] for x in picked], [other])

    def test_retested_replacement_uses_normal_status(self):
        cfg, rows = inputs()
        rows[0].update(decision="TV verified", samsung="works")
        selected, _ = select([entry()], rows, cfg)
        self.assertEqual(selected[0]["_decision"], "TV verified")
        self.assertFalse(selected[0].get("_provisional_restoration", False))

if __name__ == "__main__":
    unittest.main()
