import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

from epg_prepare import prepare_epg_channels


class EpgSiteOverrideTests(unittest.TestCase):
    def test_local_override_adds_missing_exact_provider_mapping(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            playlist = root / "ro.m3u"
            playlist.write_text(
                "\n".join([
                    "#EXTM3U",
                    '#EXTINF:-1 tvg-id="Antena3CNN.ro",Antena 3 CNN',
                    "https://example.test/antena3",
                    "",
                ]),
                encoding="utf-8",
            )

            provider_dir = root / "epg" / "sites" / "programetv.ro"
            provider_dir.mkdir(parents=True)
            (provider_dir / "programetv.ro.channels.xml").write_text(
                """<?xml version="1.0" encoding="UTF-8"?>
<channels>
  <channel site="programetv.ro" lang="ro" xmltv_id="" site_id="antena-3-cnn">Antena 3 CNN</channel>
  <channel site="programetv.ro" lang="ro" xmltv_id="" site_id="antena-3-cnn-hd">Antena 3 CNN HD</channel>
</channels>
""",
                encoding="utf-8",
            )

            override_dir = root / "overrides" / "programetv.ro"
            override_dir.mkdir(parents=True)
            (override_dir / "programetv.ro.tomas.channels.xml").write_text(
                """<?xml version="1.0" encoding="UTF-8"?>
<channels>
  <channel site="programetv.ro" lang="ro" xmltv_id="Antena3CNN.ro" site_id="antena-3-cnn">Antena 3 CNN</channel>
</channels>
""",
                encoding="utf-8",
            )

            output = root / "channels.xml"
            report = prepare_epg_channels(
                playlist_path=playlist,
                epg_root=root / "epg",
                sites=["programetv.ro"],
                output_path=output,
                report_path=root / "coverage.json",
                site_override_root=root / "overrides",
            )

            self.assertEqual(report["matched_tvg_ids"], 1)
            self.assertEqual(report["match_types"], {"exact": 1})
            item = report["matched"][0]
            self.assertEqual(item["provider"], "programetv.ro")
            self.assertEqual(item["provider_xmltv_id"], "Antena3CNN.ro")
            self.assertEqual(item["provider_name"], "Antena 3 CNN")

            channel = ET.parse(output).getroot().find("channel")
            self.assertIsNotNone(channel)
            self.assertEqual(channel.get("xmltv_id"), "Antena3CNN.ro")
            self.assertEqual(channel.get("site_id"), "antena-3-cnn")

    def test_reviewed_slovak_rows_map_exact_ids(self):
        expected = {"JOJSport2.sk": "joj_sport_2", "LifeTv.sk@SD": "life_tv",
                    "TV9.sk@SD": "tv9"}
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            playlist = root / "sk.m3u"
            playlist.write_text("#EXTM3U\n" + "".join(
                f'#EXTINF:-1 tvg-id="{tvg_id}",{tvg_id}\nhttps://example.test/{index}\n'
                for index, tvg_id in enumerate(expected)
            ), encoding="utf-8")
            site = root / "epg" / "sites" / "webtv.sk"
            site.mkdir(parents=True)
            (site / "webtv.sk.channels.xml").write_text(
                '<channels><channel site="webtv.sk" site_id="joj_sport_2" lang="sk" xmltv_id="">JOJ Šport 2</channel></channels>',
                encoding="utf-8")
            result = prepare_epg_channels(
                playlist_path=playlist, epg_root=root / "epg",
                sites=["webtv.sk"], output_path=root / "channels.xml",
                report_path=root / "coverage.json",
                site_override_root=Path(__file__).resolve().parents[1] / "data" / "epg_site_overrides")
            self.assertEqual(result["match_types"], {"exact": 3})
            self.assertEqual({row.get("xmltv_id"): row.get("site_id")
                              for row in ET.parse(root / "channels.xml").getroot()}, expected)

    def test_reviewed_slovak_alternatives_take_priority_over_webtv(self):
        expected = {
            "MarkizaKrimi.sk": ("mujtvprogram.cz", "1017"),
            "JOJSvet.sk": ("mujtvprogram.cz", "1060"),
            "MarkizaKlasik.sk": ("mujtvprogram.cz", "1114"),
            "JOJSport2.sk": ("mujtvprogram.cz", "1145"),
            "FolklorikaTV.sk": ("horizon.tv", "10014"),
        }
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            playlist = root / "sk.m3u"
            playlist.write_text("#EXTM3U\n" + "".join(
                f'#EXTINF:-1 tvg-id="{tvg_id}",{tvg_id}\nhttps://example.test/{index}\n'
                for index, tvg_id in enumerate(expected)
            ), encoding="utf-8")
            for site, upstream in {
                "horizon.tv": '<channel site="horizon.tv" site_id="10014" lang="sk" xmltv_id="Folklorika.sk@SD">Folklorika HD</channel>',
                "mujtvprogram.cz": '<channel site="mujtvprogram.cz" site_id="1145" lang="sk" xmltv_id="">JOJ Šport 2</channel>',
                "webtv.sk": '<channel site="webtv.sk" site_id="joj_sport_2" lang="sk" xmltv_id="JOJSport2.sk">JOJ Šport 2</channel>',
            }.items():
                directory = root / "epg" / "sites" / site
                directory.mkdir(parents=True)
                (directory / f"{site}.channels.xml").write_text(
                    f"<channels>{upstream}</channels>", encoding="utf-8")
            result = prepare_epg_channels(
                playlist_path=playlist, epg_root=root / "epg",
                sites=["horizon.tv", "mujtvprogram.cz", "webtv.sk"],
                output_path=root / "channels.xml", report_path=root / "coverage.json",
                site_override_root=Path(__file__).resolve().parents[1] / "data" / "epg_site_overrides")
            self.assertEqual(result["match_types"], {"exact": 5})
            self.assertEqual({row.get("xmltv_id"): (row.get("site"), row.get("site_id"))
                              for row in ET.parse(root / "channels.xml").getroot()}, expected)

    def test_reviewed_only_provider_excludes_unapproved_names_and_ids(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            playlist = root / "hu.m3u"
            playlist.write_text(
                '#EXTM3U\n#EXTINF:-1 tvg-id="KecskemetiTV.hu@SD",Kecskeméti Televízió\nhttps://example.test/1\n'
                '#EXTINF:-1 tvg-id="Other.hu",Other\nhttps://example.test/2\n'
                '#EXTINF:-1 tvg-id="Explicit.hu",Explicit\nhttps://example.test/3\n',
                encoding="utf-8")
            site = root / "epg" / "sites" / "port.hu"
            site.mkdir(parents=True)
            (site / "port.hu.channels.xml").write_text(
                '<channels>'
                '<channel site="port.hu" site_id="196" lang="hu" xmltv_id="">Kecskeméti Televízió</channel>'
                '<channel site="port.hu" site_id="278" lang="hu" xmltv_id="">Gyöngyösi TV</channel>'
                '<channel site="port.hu" site_id="297" lang="hu" xmltv_id="">Balaton Televízió</channel>'
                '<channel site="port.hu" site_id="14" lang="hu" xmltv_id="">National Geographic</channel>'
                '<channel site="port.hu" site_id="35" lang="hu" xmltv_id="">Disney Channel</channel>'
                '<channel site="port.hu" site_id="141" lang="hu" xmltv_id="">National Geographic Wild</channel>'
                '<channel site="port.hu" site_id="236" lang="hu" xmltv_id="">Nick Jr.</channel>'
                '<channel site="port.hu" site_id="363" lang="hu" xmltv_id="">ATV Extra</channel>'
                '<channel site="port.hu" site_id="999" lang="hu" xmltv_id="">Other</channel>'
                '<channel site="port.hu" site_id="998" lang="hu" xmltv_id="Explicit.hu">Explicit</channel>'
                '</channels>', encoding="utf-8")
            report = prepare_epg_channels(
                playlist_path=playlist, epg_root=root / "epg",
                sites=["reviewed:port.hu"], output_path=root / "channels.xml",
                report_path=root / "coverage.json",
                site_override_root=Path(__file__).resolve().parents[1] / "data" / "epg_site_overrides")
            self.assertEqual(report["matched_tvg_ids"], 1)
            self.assertEqual(set(report["unmatched_tvg_ids"]), {"Other.hu", "Explicit.hu"})
            self.assertEqual(ET.parse(root / "channels.xml").getroot()[0].get("site_id"), "196")

    def test_reviewed_only_provider_rejects_unverified_site_row(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            playlist = root / "hu.m3u"
            playlist.write_text('#EXTM3U\n#EXTINF:-1 tvg-id="Example.hu",Example\nhttps://example.test/1\n',
                                encoding="utf-8")
            site = root / "epg" / "sites" / "port.hu"
            site.mkdir(parents=True)
            (site / "port.hu.channels.xml").write_text(
                '<channels><channel site="port.hu" site_id="1" lang="hu" xmltv_id="">Example</channel></channels>',
                encoding="utf-8")
            overrides = root / "overrides" / "port.hu"
            overrides.mkdir(parents=True)
            (overrides / "reviewed.channels.xml").write_text(
                '<channels><channel site="port.hu" site_id="2" lang="hu" xmltv_id="Example.hu">Example</channel></channels>',
                encoding="utf-8")
            with self.assertRaisesRegex(RuntimeError, "Unverified reviewed EPG row"):
                prepare_epg_channels(
                    playlist_path=playlist, epg_root=root / "epg",
                    sites=["reviewed:port.hu"], output_path=root / "channels.xml",
                    report_path=root / "coverage.json", site_override_root=root / "overrides")

    def test_exact_reviewed_hungarian_mappings(self):
        cases = {
            "port.hu": [
                ("196", "Kecskeméti Televízió", "KecskemetiTV.hu@SD"),
                ("278", "Gyöngyösi TV", "GyongyosiTV.hu@SD"),
                ("297", "Balaton Televízió", "BalatonTV.hu@SD"),
                ("14", "National Geographic", "NationalGeographic.hu@SD"),
                ("35", "Disney Channel", "DisneyChannel.hu@SD"),
                ("141", "National Geographic Wild", "NationalGeographicWild.hu@SD"),
                ("236", "Nick Jr.", "NickJr.hu@SD"),
                ("363", "ATV Extra", "ATVSpirit.hu@SD"),
            ],
        }
        for provider, rows in cases.items():
            with self.subTest(provider=provider), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                language = "hu"
                site = root / "epg" / "sites" / provider
                site.mkdir(parents=True)
                (site / f"{provider}.channels.xml").write_text(
                    "<channels>" + "".join(
                        f'<channel site="{provider}" site_id="{site_id}" lang="{language}" xmltv_id="">{name}</channel>'
                        for site_id, name, _ in rows
                    ) + "</channels>", encoding="utf-8")
                playlist = root / "playlist.m3u"
                playlist.write_text("#EXTM3U\n" + "".join(
                    f'#EXTINF:-1 tvg-id="{tvg_id}",{name}\nhttps://example.test/{index}\n'
                    for index, (_, name, tvg_id) in enumerate(rows)
                ), encoding="utf-8")
                report = prepare_epg_channels(
                    playlist_path=playlist, epg_root=root / "epg",
                    sites=[f"reviewed:{provider}"], output_path=root / "channels.xml",
                    report_path=root / "coverage.json",
                    site_override_root=Path(__file__).resolve().parents[1] / "data" / "epg_site_overrides")
                self.assertEqual(report["match_types"], {"exact": len(rows)})
                self.assertEqual({row.get("xmltv_id"): row.get("site_id")
                                  for row in ET.parse(root / "channels.xml").getroot()},
                                 {tvg_id: site_id for site_id, _, tvg_id in rows})

    def test_pinned_upstream_exact_mapping_keeps_priority(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            playlist = root / "ro.m3u"
            playlist.write_text(
                "#EXTM3U\n"
                '#EXTINF:-1 tvg-id="Example.ro@SD",Example\n'
                "https://example.test/example\n",
                encoding="utf-8",
            )

            provider_dir = root / "epg" / "sites" / "programetv.ro"
            provider_dir.mkdir(parents=True)
            (provider_dir / "programetv.ro.channels.xml").write_text(
                """<?xml version="1.0" encoding="UTF-8"?>
<channels>
  <channel site="programetv.ro" lang="ro" xmltv_id="Example.ro@SD" site_id="upstream">Example</channel>
</channels>
""",
                encoding="utf-8",
            )

            override_dir = root / "overrides" / "programetv.ro"
            override_dir.mkdir(parents=True)
            (override_dir / "programetv.ro.tomas.channels.xml").write_text(
                """<?xml version="1.0" encoding="UTF-8"?>
<channels>
  <channel site="programetv.ro" lang="ro" xmltv_id="Example.ro@SD" site_id="override">Example</channel>
</channels>
""",
                encoding="utf-8",
            )

            output = root / "channels.xml"
            prepare_epg_channels(
                playlist_path=playlist,
                epg_root=root / "epg",
                sites=["programetv.ro"],
                output_path=output,
                report_path=root / "coverage.json",
                site_override_root=root / "overrides",
            )

            channel = ET.parse(output).getroot().find("channel")
            self.assertIsNotNone(channel)
            self.assertEqual(channel.get("site_id"), "upstream")


if __name__ == "__main__":
    unittest.main()
