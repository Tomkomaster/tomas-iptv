import copy
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from iptv.tv_trials import select_main_playlist_tv_trials
from iptv.playlist_writer import write_m3u_playlist
from iptv.publication import rewrite_entry_lines
from iptv.channel_identity import strip_custom_prefix
from country_language import normalize_country_code


URL = "https://example.test/backup.m3u8"
OLD = "https://example.test/current.m3u8"
ID = "Example.hu@SD"


def inputs():
    entry = {
        "url": URL, "tvg_id": ID, "channel_name": "Example TV",
        "country_code": "HU", "source_country_code": "HU",
        "published_name": "[HU ?] Example TV Feed 2", "_decision": "Needs review",
        "group_title": "Hungary | General",
        "lines": [f'#EXTINF:-1 tvg-id="{ID}" group-title="Hungary | General",Example TV', URL],
        "_audit": {
            "stream_url": URL, "playlist_country_code": "HU", "tvg_id": ID,
            "decision": "Needs review", "vlc": "works", "samsung": "not_tested",
        },
    }
    stable = {**entry, "url": OLD, "published_name": "[HU OK] Example TV",
              "lines": [entry["lines"][0], OLD]}
    cfg = {"stable_playlist": {"main_playlist_tv_trials": {"approved_on": "2026-12-17", "feeds": [
        {"stream_url": URL, "playlist_country_code": "HU", "tvg_id": ID, "label": "Example TV Feed 2"}
    ]}}}
    return entry, stable, cfg


class MainPlaylistTVTrialsTests(unittest.TestCase):
    def test_exact_pc_pass_appended_and_named_without_changing_stable_or_audit(self):
        entry, stable, cfg = inputs()
        before = copy.deepcopy((entry, stable, cfg))
        trials, report = select_main_playlist_tv_trials([entry], [stable], cfg)
        self.assertEqual(len(trials), 1)
        self.assertEqual(trials[0]["published_name"], "[HU ?] Example TV Feed 2 [TV TEST]")
        self.assertEqual(trials[0]["group_title"], "TV Testing")
        self.assertEqual(trials[0]["_decision"], "Needs review")
        self.assertEqual(report["summary"], {"requested": 1, "active": 1, "skipped": 0})
        self.assertEqual((entry, stable, cfg), before)
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "tv.m3u"
            write_m3u_playlist(path, cfg, [stable] + trials, "test", "Main", name_style="country",
                               strip_custom_prefix=strip_custom_prefix,
                               normalize_country_code=normalize_country_code,
                               rewrite_entry_lines=rewrite_entry_lines)
            text = path.read_text()
        self.assertIn("[HU] Example TV\n" + OLD, text)
        self.assertIn('group-title="TV Testing",[HU] Example TV Feed 2 [TV TEST]\n' + URL, text)
        self.assertEqual(text.count("#EXTINF"), 2)
        self.assertEqual(text.count("tvg-id="), 2)

    def test_both_untested_devices_can_use_one_approved_main_playlist_trial(self):
        entry, stable, cfg = inputs()
        entry["_audit"]["vlc"] = "not_tested"
        before = copy.deepcopy((entry, stable, cfg))
        trials, report = select_main_playlist_tv_trials([entry], [stable], cfg)
        self.assertEqual(len(trials), 1)
        self.assertEqual(trials[0]["group_title"], "TV Testing")
        self.assertEqual(trials[0]["_decision"], "Needs review")
        self.assertEqual(report["summary"], {"requested": 1, "active": 1, "skipped": 0})
        self.assertEqual((entry, stable, cfg), before)

    def test_no_general_policy_expansion(self):
        entry, stable, cfg = inputs()
        other = {**entry, "url": "https://example.test/unapproved.m3u8"}
        trials, _ = select_main_playlist_tv_trials([entry, other], [stable], {})
        self.assertEqual(trials, [])

    def test_rejects_pc_failure_tv_outcome_mismatch_blocked_or_excluded(self):
        for field, value in [("vlc", "generic_error"), ("samsung", "works"),
                             ("samsung", "generic_error"), ("exclude_from_playlist", True),
                             ("stream_url", OLD), ("playlist_country_code", "SK"), ("tvg_id", "Wrong.hu")]:
            with self.subTest(field=field, value=value):
                entry, stable, cfg = inputs()
                entry["_audit"][field] = value
                trials, report = select_main_playlist_tv_trials([entry], [stable], cfg)
                self.assertEqual(trials, [])
                self.assertEqual(report["summary"]["skipped"], 1)
        entry, stable, cfg = inputs()
        entry["source_flags"] = ["Offline"]
        self.assertEqual(select_main_playlist_tv_trials([entry], [stable], cfg)[0], [])
        entry, stable, cfg = inputs()
        entry["_decision"] = "Rejected"
        self.assertEqual(select_main_playlist_tv_trials([entry], [stable], cfg)[0], [])

    def test_missing_ambiguous_already_published_and_duplicate_trials(self):
        entry, stable, cfg = inputs()
        for candidates, current in [([], [stable]), ([entry, entry], [stable]), ([entry], [entry])]:
            self.assertEqual(select_main_playlist_tv_trials(candidates, current, cfg)[0], [])
        cfg["stable_playlist"]["main_playlist_tv_trials"]["feeds"] *= 2
        self.assertEqual(len(select_main_playlist_tv_trials([entry], [stable], cfg)[0]), 1)

    def test_blank_tvg_id_can_be_explicitly_allowlisted(self):
        entry, stable, cfg = inputs()
        entry["tvg_id"] = entry["_audit"]["tvg_id"] = ""
        cfg["stable_playlist"]["main_playlist_tv_trials"]["feeds"][0]["tvg_id"] = ""
        self.assertEqual(len(select_main_playlist_tv_trials([entry], [stable], cfg)[0]), 1)
