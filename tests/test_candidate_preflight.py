import unittest

from tools.candidate_preflight import select_candidates


CANDIDATE = {"country": "HU", "channel": "Example", "url": "https://example.com/stream.m3u8"}

def audit(**kwargs):
    return {"stream_url": CANDIDATE["url"], "output_country_code": "HU",
            "in_stable_playlist": "False", "exclude_from_playlist": "False",
            "decision": "Needs review", "samsung": "not_tested", **kwargs}


def playlist_entry(**kwargs):
    return {"stream_url": CANDIDATE["url"], "language_code": "HU", **kwargs}


class CandidatePreflightTests(unittest.TestCase):
    def test_untested_candidate_selected_and_duplicate_skipped(self):
        selected, skipped = select_candidates([CANDIDATE, CANDIDATE], [audit()], [playlist_entry()])
        self.assertEqual(len(selected), 1)
        self.assertEqual(len(skipped), 1)

    def test_verified_failed_and_excluded_candidates_skipped(self):
        for row in [audit(in_stable_playlist="True"), audit(samsung="generic_error"),
                    audit(samsung="works"), audit(decision="Rejected"),
                    audit(exclude_from_playlist="True")]:
            with self.subTest(row=row):
                selected, skipped = select_candidates([CANDIDATE], [row], [playlist_entry()])
                self.assertEqual(selected, [])
                self.assertEqual(len(skipped), 1)

    def test_exact_url_and_country_required(self):
        for rows in [[playlist_entry(language_code="CZ")],
                     [playlist_entry(stream_url="https://example.com/other.m3u8")], []]:
            self.assertFalse(select_candidates([CANDIDATE], [audit()], rows)[0])
        self.assertTrue(select_candidates([CANDIDATE], [audit()],
            [playlist_entry(stream_url="https://example.com:443/stream.m3u8")])[0])

    def test_ambiguous_and_cross_country_stable_rows_skipped(self):
        self.assertFalse(select_candidates([CANDIDATE], [audit(), audit()], [playlist_entry()])[0])
        self.assertFalse(select_candidates([CANDIDATE],
            [audit(), audit(output_country_code="CZ", in_stable_playlist="True")], [playlist_entry()])[0])


if __name__ == "__main__":
    unittest.main()
