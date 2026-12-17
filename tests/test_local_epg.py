import json
import tempfile
import unittest
import xml.etree.ElementTree as ET
from datetime import date
from pathlib import Path

from local_epg import (
    Programme,
    html_lines,
    tvsk_lines,
    parse_tvsk_cool,
    sources_for,
    overlay_local_epg,
    parse_cegled,
    parse_eger,
    parse_entries,
    parse_mako,
    parse_kapos,
    parse_jaszsag,
    parse_lifetv,
    parse_ozd,
    parse_tvmustra,
)


class LocalEpgTests(unittest.TestCase):
    def test_tvsk_cool_only_exact_channel_date_and_timed_rows(self):
        def row(start, stop, title):
            return f'<li><a href="/program/test"><span><time datetime="{start}">start</time><span>do {stop}</span></span><span class="text-lead font-medium leading-snug">{title}</span><span>Unrelated description</span></a></li>'
        raw = '<h1><span>Prima COOL SK</span><span>TV program dnes <span>·</span> štvrtok 17. decembra 2026</span></h1>'
        raw += row("2026-12-16T23:10:00+01:00", "00:10", "Yesterday")
        raw += row("2026-12-17T08:00:00+01:00", "09:00", "Morning")
        raw += row("2026-12-17T11:00:00+01:00", "12:00", "Magazine")
        raw += row("2026-12-17T23:10:00+01:00", "00:15", "Late")
        raw += '<a href="/program/promo">21:00 Unrelated promo</a>'
        lines = tvsk_lines(raw)
        day = date(2026, 12, 17)
        programmes = parse_tvsk_cool(lines, day)
        self.assertEqual([p.title for p in programmes], ["Morning", "Magazine", "Late"])
        self.assertEqual(programmes[0].stop.hour, 9)
        self.assertEqual(programmes[-1].stop.date(), date(2026, 12, 18))
        self.assertEqual(programmes[-1].stop.minute, 15)
        self.assertEqual(parse_tvsk_cool(lines, date(2026, 12, 18)), [])
        self.assertEqual(parse_tvsk_cool(tvsk_lines(raw.replace("Prima COOL SK", "Prima COOL")), day), [])
        self.assertEqual(parse_tvsk_cool(tvsk_lines(raw.replace("štvrtok", "piatok")), day), [])
        conflict = raw + row("2026-12-17T08:30:00+01:00", "09:30", "Overlap")
        self.assertEqual(parse_tvsk_cool(tvsk_lines(conflict), day), [])

    def test_tvsk_fallback_only_fills_exact_uncovered_playlist_channel(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            playlist, guide, coverage, report = [root / name for name in
                ("tv.m3u", "guide.xml", "coverage.json", "report.json")]
            playlist.write_text('#EXTM3U\n#EXTINF:-1 tvg-id="PrimaCoolSK.sk@SD",Prima Cool SK\nhttps://example.test/live.m3u8\n')
            ET.ElementTree(ET.Element("tv")).write(guide, encoding="utf-8")
            coverage.write_text(json.dumps({"matched": [], "tvg_id_countries": {"PrimaCoolSK.sk@SD": "SK"},
                                            "countries": {"SK": {}}}))
            lines = ["TVSK H1: Prima COOL SK TV program · štvrtok 17. decembra 2026"]
            lines += [f"2026-12-17T{hour:02}:00:00+01:00\t{hour:02}:30\tProgramme {hour}"
                      for hour in range(7, 15)]
            called = []
            def fetcher(url, timeout):
                called.append(url)
                return lines
            args = dict(playlist_path=playlist, guide_path=guide, coverage_path=coverage,
                        report_path=report, reference_date=date(2026, 12, 17),
                        future_days=7, timeout=1, fetcher=fetcher)
            output = overlay_local_epg(**args)
            self.assertEqual(output["summary"]["filled_channels"], 1)
            self.assertEqual(called, ["https://tv.sk/tv/prima-cool-sk/2026-12-17"])
            nodes = ET.parse(guide).getroot().findall("programme")
            self.assertEqual(len(nodes), 8)
            self.assertEqual(nodes[0].get("stop"), "20261217073000 +0100")
            self.assertTrue(all(n.get("channel") == "PrimaCoolSK.sk@SD" for n in nodes))
            self.assertEqual(overlay_local_epg(**args)["summary"]["filled_channels"], 0)
            self.assertEqual(len(called), 1)

    def test_explicit_tvsk_stop_times_survive_xmltv(self):
        from local_epg import Source, append_channel_programmes
        day = date(2026, 12, 17)
        lines = ["TVSK H1: Prima COOL SK TV program · štvrtok 17. decembra 2026",
                 "2026-12-17T23:10:00+01:00\t00:15\tLate"]
        root = ET.Element("tv")
        append_channel_programmes(root, Source("PrimaCoolSK.sk@SD", "Prima Cool SK", "tv.sk",
                                  "tvsk_cool", "https://example.test", language="sk"),
                                  parse_tvsk_cool(lines, day))
        self.assertEqual(root.find("programme").get("stop"), "20261218001500 +0100")

    def test_lifetv_requires_explicit_date_correct_weekday_and_inline_titles(self):
        lines = [
            "Streda 16.12.2026", "08:00 Earlier programme",
            "Štvrtok 17.12.2026", "05:10 Morning", "Premiérový blok",
            "17:30 Magazine", "23:00 Night programme",
            "Medzi jednotlivými programami si môžete pozrieť videoklipy!",
            "23:30 Unrelated footer",
            "Piatok 18.12.2026", "05:00 Next day",
        ]
        day = date(2026, 12, 17)
        result = parse_lifetv(lines, day)
        self.assertEqual([p.title for p in result], ["Morning", "Magazine", "Night programme"])
        self.assertEqual(parse_lifetv(lines, date(2027, 12, 17)), [])
        self.assertEqual(parse_lifetv(["Piatok 17.12.2026", "08:00 Wrong day"], day), [])
        self.assertEqual(parse_lifetv(["Štvrtok 17.12.2026", "08:00 First",
                                      "Štvrtok 17.12.2026", "09:00 Second"], day), [])
        self.assertEqual(parse_lifetv(["Štvrtok 17.12.2026", "08:00 First",
                                      "08:00 Conflict"], day), [])

    def test_lifetv_elementor_desktop_labels_and_mobile_schedule_panels(self):
        raw = """
        <div class="elementor-tabs-wrapper">
          <div id="elementor-tab-title-1"><a href="">Streda 16.12.2026</a></div>
          <div id="elementor-tab-title-2"><a href="">Štvrtok 17.12.2026</a></div>
          <div id="elementor-tab-title-3"><a href="">Piatok 18.12.2026</a></div>
        </div>
        <div class="elementor-tabs-content-wrapper">
          <div class="elementor-tab-mobile-title">Streda 16.12.2026</div>
          <div id="elementor-tab-content-1"><p><b>08:00</b> Previous day</p></div>
          <div class="elementor-tab-mobile-title">Štvrtok 17.12.2026</div>
          <div id="elementor-tab-content-2">
            <p><b>05:10</b> Morning programme<span>&nbsp;</span></p>
            <p><b>18:20</b> Evening programme</p>
            <p>Medzi jednotlivými programami si môžete pozrieť videoklipy!</p>
          </div>
          <div class="elementor-tab-mobile-title">Piatok 18.12.2026</div>
          <div id="elementor-tab-content-3"><p><b>06:00</b> Next day</p></div>
        </div>"""
        lines = html_lines(raw)
        result = parse_lifetv(lines, date(2026, 12, 17))
        self.assertEqual([p.title for p in result], ["Morning programme", "Evening programme"])
        self.assertEqual([p.title for p in parse_lifetv(lines, date(2026, 12, 18))], ["Next day"])

    def test_lifetv_overlay_multiday_slovak_and_no_missing_day_bridge(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            playlist, guide, coverage, report = [root / name for name in
                ("tv.m3u", "guide.xml", "coverage.json", "report.json")]
            playlist.write_text('#EXTM3U\n#EXTINF:-1 tvg-id="LifeTv.sk@SD",Life TV\nhttps://example.test/live.m3u8\n')
            ET.ElementTree(ET.Element("tv")).write(guide, encoding="utf-8")
            coverage.write_text(json.dumps({"matched": [], "tvg_id_countries": {"LifeTv.sk@SD": "SK"},
                                            "countries": {"SK": {}}}))
            schedule = []
            for heading in ("Štvrtok 17.12.2026", "Piatok 18.12.2026", "Nedeľa 20.12.2026"):
                schedule += [heading] + [f"{h:02}:00 Programme {h}" for h in range(5, 12)] + ["23:00 Late programme"]
            calls = []
            def fetcher(url, timeout):
                calls.append(url)
                return schedule
            result = overlay_local_epg(
                playlist_path=playlist, guide_path=guide, coverage_path=coverage,
                report_path=report, reference_date=date(2026, 12, 17),
                future_days=7, timeout=1, fetcher=fetcher)
            self.assertEqual(calls, ["https://www.lifetv.sk/program/"])
            self.assertEqual(result["summary"]["filled_channels"], 1)
            nodes = ET.parse(guide).getroot().findall("programme")
            self.assertEqual(len(nodes), 16)
            self.assertTrue(all(n.find("title").get("lang") == "sk" for n in nodes))
            self.assertEqual(nodes[7].get("stop"), "20261218000000 +0100")
            self.assertFalse(any(n.get("start").startswith("20261220") for n in nodes))
            data = json.loads(coverage.read_text())
            self.assertEqual(data["matched"][0]["provider"], "lifetv.sk")
            self.assertEqual(data["countries"]["SK"]["matched_tvg_ids"], 1)

    def test_regional_sources_match_stable_playlist_ids(self):
        sources = {x.kind: x.tvg_id for x in sources_for(date(2026, 12, 17))}
        self.assertEqual(sources["kapos"], "KaposTV.hu")
        self.assertEqual(sources["ozd"], "OzdiVarosiTV.hu")

    def test_kapos_exact_date_and_split_table_cells(self):
        lines = [
            "2026. December 08. - Kedd", "08.00", "Previous day",
            "2026. December 09. - Szerda", "08.00", "Morning",
            "17.00 | Magazine", "19.00 News",
            "2026. December 10. - Csütörtök", "08.00 Next day",
        ]
        result = parse_kapos(lines, date(2026, 12, 9))
        self.assertEqual([x.title for x in result], ["Morning", "Magazine", "News"])
        self.assertTrue(all(x.start.date() == date(2026, 12, 9) for x in result))
        self.assertEqual(parse_kapos(lines, date(2027, 12, 9)), [])

    def test_jaszsag_exact_year_and_weekday_required(self):
        lines = ["2026.12.09. Szerda", "06:00 Morning", "18:00 News",
                 "2026.12.10. Csütörtök", "06:00 Other day"]
        self.assertEqual([x.title for x in parse_jaszsag(lines, date(2026, 12, 9))],
                         ["Morning", "News"])
        self.assertEqual(parse_jaszsag(lines, date(2026, 12, 8)), [])
        self.assertEqual(parse_jaszsag(["2026.12.09. Kedd", "06:00 News"],
                                       date(2026, 12, 9)), [])

    def test_dated_regional_duplicate_sections_or_times_are_rejected(self):
        heading = "2026.12.09. Szerda"
        self.assertEqual(parse_jaszsag([heading, "06:00 First", heading, "07:00 Second"],
                                       date(2026, 12, 9)), [])
        self.assertEqual(parse_jaszsag([heading, "06:00 First", "06:00 Second"],
                                       date(2026, 12, 9)), [])

    def test_parse_entries_handles_alternating_titles_and_midnight_rollover(self):
        programmes = parse_entries(
            [
                "20:00",
                "Evening show",
                "23:30",
                "Late movie",
                "00:45",
                "After midnight",
            ],
            date(2026, 8, 11),
            allow_rollover=True,
        )
        self.assertEqual([item.title for item in programmes], [
            "Evening show",
            "Late movie",
            "After midnight",
        ])
        self.assertEqual(programmes[2].start.date(), date(2026, 8, 12))

    def test_cegled_selects_only_current_weekday(self):
        programmes = parse_cegled(
            [
                "Hétfő",
                "18:00 Monday News",
                "Kedd",
                "0:00 Képújság",
                "18:00 Híradó",
                "18:20 Háttér",
                "Szerda",
                "18:00 Wednesday News",
            ],
            date(2026, 8, 11),
        )
        self.assertEqual(
            [item.title for item in programmes],
            ["Képújság", "Híradó", "Háttér"],
        )

    def test_tvmustra_stops_before_recommendation_times(self):
        programmes = parse_tvmustra(
            [
                "FILMBOX+ One",
                "TV Műsor",
                "20:00",
                "Main movie",
                "23:55",
                "Late movie",
                "01:30",
                "Night movie",
                "Épp most megy",
                "11:45",
                "Unrelated recommendation",
            ],
            date(2026, 8, 11),
        )
        self.assertEqual(len(programmes), 3)
        self.assertEqual(programmes[-1].title, "Night movie")
        self.assertEqual(programmes[-1].start.date(), date(2026, 8, 12))

    def test_overlay_fills_exact_uncovered_id_and_updates_coverage(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            playlist = root / "tv.m3u"
            guide = root / "guide.xml"
            coverage = root / "coverage.json"
            report = root / "local.json"

            playlist.write_text(
                '#EXTM3U\n#EXTINF:-1 tvg-id="CeglediVarosiTelevizio.hu",Cegléd\n'
                'https://example.test/live.m3u8\n',
                encoding="utf-8",
            )
            ET.ElementTree(ET.Element("tv")).write(
                guide,
                encoding="utf-8",
                xml_declaration=True,
            )
            coverage.write_text(
                json.dumps({
                    "playlist_tvg_ids": 1,
                    "matched_tvg_ids": 0,
                    "matched": [],
                    "unmatched_tvg_ids": ["CeglediVarosiTelevizio.hu"],
                    "providers": {},
                    "fresh_channels_by_provider": {},
                }),
                encoding="utf-8",
            )

            fixture = [
                "Hétfő",
                "18:00 Monday",
                "Kedd",
                "0:00 Képújság",
                "18:00 Híradó",
                "18:20 Háttér",
                "Szerda",
                "18:00 Wednesday",
            ]

            def fetcher(url, timeout):
                if "ctv.hu" in url:
                    return fixture
                raise OSError("unused source")

            result = overlay_local_epg(
                playlist_path=playlist,
                guide_path=guide,
                coverage_path=coverage,
                report_path=report,
                reference_date=date(2026, 8, 11),
                future_days=7,
                timeout=1,
                fetcher=fetcher,
            )
            self.assertEqual(result["summary"]["filled_channels"], 1)

            data = json.loads(coverage.read_text(encoding="utf-8"))
            self.assertEqual(data["matched_tvg_ids"], 1)
            self.assertEqual(data["unmatched_tvg_ids"], [])
            self.assertEqual(data["matched"][0]["provider"], "ctv.hu")

            tv = ET.parse(guide).getroot()
            self.assertEqual(
                [node.get("id") for node in tv.findall("channel")],
                ["CeglediVarosiTelevizio.hu"],
            )
            self.assertEqual(len(tv.findall("programme")), 3)

    def test_overlay_does_not_replace_already_fresh_guide(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            playlist = root / "tv.m3u"
            guide = root / "guide.xml"
            coverage = root / "coverage.json"
            report = root / "local.json"

            playlist.write_text(
                '#EXTM3U\n#EXTINF:-1 tvg-id="CeglediVarosiTelevizio.hu",Cegléd\n'
                'https://example.test/live.m3u8\n',
                encoding="utf-8",
            )
            tv = ET.Element("tv")
            ET.SubElement(tv, "channel", {"id": "CeglediVarosiTelevizio.hu"})
            program = ET.SubElement(tv, "programme", {
                "channel": "CeglediVarosiTelevizio.hu",
                "start": "20260811180000 +0200",
                "stop": "20260811183000 +0200",
            })
            ET.SubElement(program, "title").text = "Existing"
            ET.ElementTree(tv).write(guide, encoding="utf-8", xml_declaration=True)
            coverage.write_text(
                json.dumps({
                    "playlist_tvg_ids": 1,
                    "matched_tvg_ids": 1,
                    "matched": [{
                        "tvg_id": "CeglediVarosiTelevizio.hu",
                        "provider": "existing.example",
                        "fresh_programmes": 1,
                    }],
                    "unmatched_tvg_ids": [],
                }),
                encoding="utf-8",
            )

            def fetcher(url, timeout):
                raise AssertionError("already-covered source should not be fetched")

            result = overlay_local_epg(
                playlist_path=playlist,
                guide_path=guide,
                coverage_path=coverage,
                report_path=report,
                reference_date=date(2026, 8, 11),
                future_days=7,
                timeout=1,
                fetcher=fetcher,
            )
            self.assertEqual(result["summary"]["filled_channels"], 0)
            data = json.loads(coverage.read_text(encoding="utf-8"))
            self.assertEqual(data["matched"][0]["provider"], "existing.example")

    def test_dated_parsers_choose_real_schedule_block(self):
        eger = parse_eger(
            [
                "Kedd: 2026. augusztus 11",
                "Szerda: 2026. augusztus 12",
                "Kedd: 2026. augusztus 11",
                "8:00 Tv Eger szignál",
                "8:01 HírAdás Plusz",
                "18:00 Híradó",
                "Szerda: 2026. augusztus 12",
            ],
            date(2026, 8, 11),
        )
        self.assertEqual(len(eger), 3)

        ozd = parse_ozd(
            [
                "2026. 08. 11",
                "2026. 08. 12",
                "2026. 08. 11",
                "18:25 A szomszéd vár ism.",
                "19:00 Ózdi Krónika",
                "19:30 Forgószínpad",
                "2026. 08. 12",
            ],
            date(2026, 8, 11),
        )
        self.assertEqual(len(ozd), 3)

    def test_mako_rejects_explicitly_stale_week(self):
        lines = [
            "2020.08.10. – 08.16.",
            "Kedd 08.11.",
            "18.00 News",
            "19.00 Film",
        ]
        self.assertEqual(parse_mako(lines, date(2026, 8, 11)), [])

    def test_mako_stops_at_later_day_even_if_tomorrow_missing(self):
        lines = [
            "2026.08.10. – 08.16.",
            "Kedd 08.11.",
            "18.00 News",
            "Csütörtök 08.13.",
            "19.00 Other day",
        ]
        programmes = parse_mako(lines, date(2026, 8, 11))
        self.assertEqual([p.title for p in programmes], ["News"])

    def test_mako_selects_exact_day_and_accepts_dot_times(self):
        programmes = parse_mako(
            [
                "Hétfő 08.10.",
                "18.00 Monday News",
                "Kedd 08.11",
                "18.00 Híradó – helyi aktuális hírek",
                "18.15 Időjárás előrejelzés",
                "18.19 Ahogy elődeink arattak Makón",
                "19.45 Híradó – helyi aktuális hírek",
                "20:00 Időjárás előrejelzés",
                "Szerda 08.12.",
                "18.00 Wednesday News",
            ],
            date(2026, 8, 11),
        )
        self.assertEqual(
            [item.title for item in programmes],
            [
                "Híradó – helyi aktuális hírek",
                "Időjárás előrejelzés",
                "Ahogy elődeink arattak Makón",
                "Híradó – helyi aktuális hírek",
                "Időjárás előrejelzés",
            ],
        )
        self.assertTrue(all(item.start.date() == date(2026, 8, 11) for item in programmes))


if __name__ == "__main__":
    unittest.main()
