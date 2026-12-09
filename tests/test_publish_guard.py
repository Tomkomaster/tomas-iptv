import tempfile
import unittest
from pathlib import Path

from tools.publish_guard import count_entries, stable_paths, validate


def playlist(count):
    return "#EXTM3U\n" + "".join(
        f"#EXTINF:-1,Channel {i}\n#EXTVLCOPT:http-user-agent=Test\nhttps://example.test/{i}\n"
        for i in range(count)
    )


class PublishGuardTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.config = {"output": "public/tv.m3u", "country_outputs": {"HU": "public/hu.m3u"},
                       "language_outputs": {"hun": "public/by-language/hun.m3u"}}

    def write(self, counts):
        for path, count in zip(stable_paths(self.config), counts):
            target = self.root / path
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(playlist(count), encoding="utf-8")

    def test_valid_playlist_with_options(self):
        self.assertEqual(count_entries(playlist(4)), 4)

    def test_rejects_bad_header(self):
        with self.assertRaises(ValueError):
            count_entries("<html>error</html>")

    def test_rejects_missing_stream(self):
        with self.assertRaises(ValueError):
            count_entries("#EXTM3U\n#EXTINF:-1,Missing\n")

    def test_passes_at_threshold(self):
        self.write([8, 8, 8])
        result = validate(self.config, self.root, lambda _: playlist(10))
        self.assertTrue(result["passed"])
        self.assertEqual(result["playlists"]["tv.m3u"]["minimum"], 8)
        self.assertEqual(len(result["playlists"]["tv.m3u"]["sha256"]), 64)

    def test_blocks_country_loss_even_when_main_grows(self):
        self.write([12, 7, 10])
        result = validate(self.config, self.root, lambda _: playlist(10))
        self.assertFalse(result["passed"])
        self.assertIn("hu.m3u", result["errors"][0])

    def test_blocks_empty_playlist(self):
        self.write([10, 0, 10])
        self.assertFalse(validate(self.config, self.root, lambda _: playlist(0))["passed"])

    def test_blocks_missing_local_output(self):
        self.write([10, 10])
        self.assertFalse(validate(self.config, self.root, lambda _: playlist(10))["passed"])

    def test_blocks_unavailable_previous_output(self):
        self.write([10, 10, 10])
        def unavailable(_):
            raise OSError("network error")
        self.assertFalse(validate(self.config, self.root, unavailable)["passed"])

    def test_disallows_paths_outside_public(self):
        self.config["output"] = "elsewhere/tv.m3u"
        with self.assertRaises(ValueError):
            stable_paths(self.config)
