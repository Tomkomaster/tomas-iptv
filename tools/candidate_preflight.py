"""Probe a small, explicitly researched set of exact unverified test feeds.

This report is advisory only and never writes audit.json or stable playlists.
"""
from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from tools.healthcheck import build_report, canonical_stream_url, read_playlist


def select_candidates(candidates, audit_rows, test_rows):
    audit = {}
    for row in audit_rows:
        audit.setdefault(canonical_stream_url(row["stream_url"]), []).append(row)
    test = {}
    for row in test_rows:
        test.setdefault(canonical_stream_url(row["stream_url"]), []).append(row)
    selected, skipped = [], []
    seen = set()
    for candidate in candidates:
        key = canonical_stream_url(candidate["url"])
        rows = audit.get(key, [])
        matches = [row for row in rows
                   if row["output_country_code"] == candidate["country"]]
        playable = [row for row in test.get(key, [])
                    if row["language_code"] == candidate["country"]]
        reason = None
        if key in seen:
            reason = "Duplicate research URL"
        elif not matches or not playable:
            reason = "Not present in current country-specific test inventory"
        elif len(matches) != 1 or len(playable) != 1:
            reason = "Ambiguous audit or test identity"
        elif any(row["in_stable_playlist"].lower() == "true" for row in rows):
            reason = "Already in stable playlist"
        elif matches[0]["decision"] != "Needs review" or matches[0]["samsung"] != "not_tested":
            reason = "No longer an untested TV candidate"
        elif matches[0]["exclude_from_playlist"].lower() == "true":
            reason = "Excluded by audit"
        seen.add(key)
        if reason:
            skipped.append({**candidate, "reason": reason})
        else:
            selected.append((candidate, playable[0]))
    return selected, skipped


def run_preflight(public_dir, manifest_path, policy_path):
    candidates = json.loads(manifest_path.read_text(encoding="utf-8"))["candidates"]
    with (public_dir / "audit.csv").open(encoding="utf-8-sig", newline="") as handle:
        audit_rows = list(csv.DictReader(handle))
    selected, skipped = select_candidates(
        candidates, audit_rows, read_playlist(public_dir / "test.m3u")
    )
    policy = json.loads(policy_path.read_text(encoding="utf-8-sig"))
    # Use only exact selected test entries, not the full 1,000+ feed playlist.
    with TemporaryDirectory() as work:
        playlist = Path(work) / "candidates.m3u"
        lines = ["#EXTM3U"]
        for candidate, entry in selected:
            lines += [
                f'#EXTINF:-1 tvg-id="{entry["tvg_id"]}",{entry["playlist_name"]}',
                entry["stream_url"],
            ]
        playlist.write_text("\n".join(lines) + "\n", encoding="utf-8")
        report = build_report(
            playlist, previous=None, health_policy=policy, workers=4,
            timeout=8, slow_start_seconds=6, max_segment_tries=1,
        )
    report["scope"] = "researched, untested TV candidates only"
    report["candidates"] = [candidate for candidate, _ in selected]
    report["skipped_candidates"] = skipped
    report["manual_testing_authority"] = (
        "Availability and declared HLS quality are advisory. "
        "Only owner TV testing can approve a feed; this report never edits audit or playlists."
    )
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--public-dir", type=Path, default=Path("public"))
    parser.add_argument("--manifest", type=Path, default=Path("data/recovery_candidates.json"))
    parser.add_argument("--policy", type=Path, default=Path("data/health_policy.json"))
    args = parser.parse_args()
    report = run_preflight(args.public_dir, args.manifest, args.policy)
    target = args.public_dir / "candidate-health.json"
    target.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f'Candidate preflight: {report["summary"]["playable"]}/{report["summary"]["total"]} playable; '
          f'{len(report["skipped_candidates"])} skipped. Advisory only.')


if __name__ == "__main__":
    main()
