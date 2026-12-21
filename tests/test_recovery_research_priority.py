import json
import unittest
from pathlib import Path

from research_priority import (
    compile_research_priority_policy,
    resolve_research_priority,
)


class RecoveryResearchPriorityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.policy = compile_research_priority_policy(
            json.loads(Path("data/research_priority.json").read_text(encoding="utf-8"))
        )

    def test_missing_mainstream_channels_have_exact_recovery_priority(self):
        cases = [
            ("SK", "Markíza", "Markiza.sk", "P1"),
            ("SK", "Dajto", "MarkizaDajto.sk", "P1"),
            ("SK", "Doma", "MarkizaDoma.sk", "P1"),
            ("SK", "TV JOJ", "TVJOJ.sk", "P1"),
            ("SK", "JOJ Plus", "JOJPlus.sk", "P1"),
            ("SK", "JOJ Krimi", "JOJWAU.sk", "P1"),
            ("SK", "JOJ Svet", "JOJSvet.sk", "P2"),
            ("SK", "Arena Sport 1", "ArenaSport1.sk@SD", "P2"),
            ("SK", "Arena Sport 2", "ArenaSport2.sk@SD", "P2"),
            ("SK", "Prima love SK", "PrimaLoveSK.sk@SD", "P2"),
            ("SK", "National Geographic", "", "P2"),
            ("RO", "Kanal D", "KanalD.ro@SD", "P1"),
            ("RO", "Kanal D2 (1080i)", "KanalD2.ro@SD", "P2"),
        ]
        for country, channel, tvg_id, expected in cases:
            with self.subTest(country=country, channel=channel):
                result = resolve_research_priority(
                    {"country": country, "channel": channel, "tvg_id": tvg_id},
                    self.policy,
                )
                self.assertEqual(result["priority"], expected)
                self.assertEqual(result["matched_by"], "tvg_id" if tvg_id else "channel")

    def test_recovery_selectors_are_scoped_and_do_not_promote_unrelated_feeds(self):
        for row in [
            {"country": "HU", "channel": "Arena Sport 1", "tvg_id": "ArenaSport1.sk@SD"},
            {"country": "SK", "channel": "Markíza", "tvg_id": "Unrelated.sk"},
            {"country": "SK", "channel": "TV Brezová", "tvg_id": "TVBrezova.sk"},
            {"country": "RO", "channel": "Nova TV Brasov", "tvg_id": "NovaTVBrasov.ro@SD"},
        ]:
            with self.subTest(row=row):
                result = resolve_research_priority(row, self.policy)
                self.assertEqual(result["priority"], "P3")
                self.assertEqual(result["matched_by"], "default")


if __name__ == "__main__":
    unittest.main()
