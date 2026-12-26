import unittest
from pathlib import Path

from tools.household_playlist import merge

ROOT = Path(__file__).resolve().parents[1]
OVERLAY = (ROOT / "data" / "household_gateway.m3u").read_text(encoding="utf-8")
MAIN = '#EXTM3U x-tvg-url="guide.xml"\r\n#EXTINF:-1,Existing station\r\nhttps://example.invalid/channel.m3u8\r\n'


class HouseholdPlaylistTests(unittest.TestCase):
    def test_preserves_main_and_appends_five(self):
        output = merge(MAIN, OVERLAY)
        self.assertTrue(output.startswith(MAIN))
        self.assertEqual(output.count("#EXTM3U"), 1)
        self.assertEqual(output.count("#EXTINF:"), 6)
        self.assertNotIn("/stream/demo.ts", output)
        self.assertNotIn("/stream/kpop.ts", output)

    def test_idempotent(self):
        output = merge(MAIN, OVERLAY)
        self.assertEqual(merge(output, OVERLAY), output)

    def test_missing_final_newline(self):
        self.assertIn("channel.m3u8\n#EXTINF:", merge(MAIN.rstrip(), OVERLAY))

    def test_invalid_overlay_rejected(self):
        for bad in (
            OVERLAY.replace("192.168.100.231", "8.8.8.8"),
            OVERLAY.replace("yt-tvs.ts", "demo.ts"),
            OVERLAY + "\n".join(OVERLAY.splitlines()[1:3]) + "\n",
            OVERLAY + "#EXTINF:-1,Missing URL\n",
            OVERLAY.replace("Home Gateway - Hungary", "Gateway Test"),
        ):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                merge(MAIN, bad)

    def test_invalid_main_rejected(self):
        with self.assertRaises(ValueError):
            merge("not a playlist", OVERLAY)
