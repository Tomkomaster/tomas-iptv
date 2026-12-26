import unittest
from pathlib import Path

from tools.household_playlist import merge

ROOT = Path(__file__).resolve().parents[1]
OVERLAY = (ROOT / "data" / "household_gateway.m3u").read_text(encoding="utf-8")
MAIN = (
    '#EXTM3U x-tvg-url="guide.xml"\r\n'
    '# Generated automatically: fixture\r\n\r\n'
    '#EXTINF:-1 group-title="Austria | General",[AT OK] A station\r\n'
    'https://example.invalid/at\r\n\r\n'
    '#EXTINF:-1 group-title="Czechia | Regional",[CZ OK] TV Morava\r\n'
    'https://example.invalid/cz1\r\n\r\n'
    '#EXTINF:-1 group-title="Czechia | General",[CZ OK] Z TV\r\n'
    'https://example.invalid/cz2\r\n\r\n'
    '#EXTINF:-1 tvg-name="Alpha, TV" group-title="Hungary | General",[HU OK] Alfa TV\r\n'
    '#EXTVLCOPT:http-user-agent=fixture\r\n'
    'https://example.invalid/hu1\r\n\r\n'
    '#EXTINF:-1 group-title="Hungary | General",[HU OK] Duna TV\r\n'
    'https://example.invalid/hu2\r\n\r\n'
    '#EXTINF:-1 group-title="Hungary | General",[HU OK] TV2\r\n'
    'https://example.invalid/hu3\r\n\r\n'
    '#EXTINF:-1 group-title="Hungary | General",[HU OK] Z TV\r\n'
    'https://example.invalid/hu4\r\n\r\n'
    '#EXTINF:-1 group-title="Slovakia | General",[SK OK] A TV\r\n'
    'https://example.invalid/sk\r\n\r\n'
    '#EXTINF:-1 group-title="TV Testing",[HU ?] Trial [TV TEST]\r\n'
    'https://example.invalid/trial\r\n'
)


class HouseholdPlaylistTests(unittest.TestCase):
    def test_inserts_five_in_expected_order(self):
        output = merge(MAIN, OVERLAY)
        labels = [line.split(',[')[-1] for line in output.splitlines() if line.startswith('#EXTINF:')]
        self.assertEqual(labels, [
            'AT OK] A station', 'CZ OK] TV Morava', 'CZ TV] TVS',
            'CZ OK] Z TV', 'HU OK] Alfa TV', 'HU TV] Bátor Televízió',
            'HU OK] Duna TV', 'HU TV] Szombathelyi Televízió',
            'HU OK] TV2', 'HU TV] TV2040 Budaörs', 'HU OK] Z TV',
            'HU TV] Újbuda TV', 'SK OK] A TV', 'HU ?] Trial [TV TEST]',
        ])
        self.assertEqual(output.count("#EXTM3U"), 1)
        self.assertNotIn("/stream/demo.ts", output)
        self.assertNotIn("/stream/kpop.ts", output)

    def test_original_bytes_preserved(self):
        output = merge(MAIN, OVERLAY)
        lines = OVERLAY.splitlines()[1:]
        for i in range(0, len(lines), 2):
            output = output.replace(lines[i] + "\r\n" + lines[i+1] + "\r\n\r\n", "")
        self.assertEqual(output, MAIN)

    def test_idempotent(self):
        output = merge(MAIN, OVERLAY)
        self.assertEqual(merge(output, OVERLAY), output)

    def test_missing_final_newline(self):
        main = "#EXTM3U\n#EXTINF:-1,Station\nhttps://example.invalid/channel.m3u8"
        self.assertIn("channel.m3u8\n#EXTINF:", merge(main, OVERLAY))

    def test_invalid_overlay_rejected(self):
        for bad in (
            OVERLAY.replace("192.168.100.231", "8.8.8.8"),
            OVERLAY.replace("yt-tvs.ts", "demo.ts"),
            OVERLAY + "\n".join(OVERLAY.splitlines()[1:3]) + "\n",
            OVERLAY + "#EXTINF:-1,Missing URL\n",
            OVERLAY.replace("Hungary | General", "Gateway Test"),
            OVERLAY.replace("[HU TV]", "[CZ TV]"),
        ):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                merge(MAIN, bad)

    def test_invalid_main_rejected(self):
        with self.assertRaises(ValueError):
            merge("not a playlist", OVERLAY)
