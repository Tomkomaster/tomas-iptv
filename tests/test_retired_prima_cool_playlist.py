import json
import tempfile
import unittest
from pathlib import Path

import build


class RetiredPrimaCoolPlaylistTests(unittest.TestCase):
    def test_retired_file_is_not_generated_but_channel_stays_in_normal_playlists(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            public = root / "public"
            public.mkdir()
            retired = public / "prima-cool.m3u"
            retired.write_text("#EXTM3U\n# obsolete\n", encoding="utf-8")
            url = "https://example.test/prima-cool.m3u8"
            (root / "cz.m3u").write_text(
                '#EXTM3U\n#EXTINF:-1 tvg-id="PrimaCool.cz@SD",Prima Cool\n'
                + url + "\n", encoding="utf-8")
            (root / "config.json").write_text(json.dumps({
                "site_title": "Test",
                "country_names": {"CZ": "Czechia"},
                "country_outputs": {"CZ": "public/cz.m3u"},
                "language_names": {"ces": "Czech"},
                "language_outputs": {"ces": "public/by-language/ces.m3u"},
                "output": "public/tv.m3u",
                "test_output": "public/test.m3u",
                "audit_path": "audit.json",
                "sources": [{"name": "Czechia", "path": "cz.m3u",
                             "country_code": "CZ", "language_codes": ["ces"]}],
            }), encoding="utf-8")
            (root / "audit.json").write_text(json.dumps([{
                "channel": "Prima Cool", "stream_url": url,
                "tvg_id": "PrimaCool.cz@SD", "playlist_country_code": "CZ",
                "output_country_code": "CZ", "expected_language_codes": ["ces"],
                "observed_language_codes": ["ces"],
                "vlc": "works", "samsung": "works",
                "exclude_from_playlist": False,
            }]), encoding="utf-8")

            old_root = build.ROOT
            try:
                build.ROOT = root
                for _ in range(2):
                    build.main(strict=True)
                    self.assertFalse(retired.exists(), "obsolete standalone file survived")
                    for output in ("tv.m3u", "cz.m3u", "by-language/ces.m3u", "test.m3u"):
                        playlist = (public / output).read_text(encoding="utf-8")
                        self.assertEqual(playlist.count(url), 1, output)
                        self.assertIn("Prima Cool", playlist, output)
            finally:
                build.ROOT = old_root


if __name__ == "__main__":
    unittest.main()
