"""Produce an advisory recovery queue from existing audit and health evidence."""
from __future__ import annotations

import argparse
import csv
import json
from collections import Counter, defaultdict
from pathlib import Path
from urllib.parse import urlparse

from tools.healthcheck import canonical_stream_url
from tools.research_exports import channel_key, row_country, normalize_tvg_id, truthy

SAFE = {"Verified", "TV verified"}
REVIEW = {"Needs review", "PC only"}


def url_key(row):
    return canonical_stream_url(str(row.get("stream_url") or ""))


def hostname(row):
    try:
        return urlparse(str(row.get("stream_url") or "")).hostname or ""
    except ValueError:
        return ""


def exact_key(row):
    if row_country(row) == "UNKNOWN" or not normalize_tvg_id(row.get("tvg_id")):
        return None
    return channel_key(row)


def recovery_report(rows, health, failover):
    stable = defaultdict(list)
    current = defaultdict(list)
    for row in rows:
        key = url_key(row)
        if not key:
            continue
        if truthy(row.get("in_stable_playlist")):
            stable[key].append(row)
        identity = exact_key(row)
        if identity and truthy(row.get("in_playlist")) and not truthy(row.get("exclude_from_playlist")):
            current[identity].append(row)

    probes = {url_key(row): row for row in failover.get("streams", [])
              if url_key(row) and row.get("usable_evidence") is True}
    queue = []
    for stream in health.get("streams", []):
        if stream.get("success") is True or stream.get("actionable_failure") is not True:
            continue
        matches = stable.get(url_key(stream), [])
        identities = {exact_key(row) for row in matches}
        identity = next(iter(identities)) if len(identities) == 1 else None
        row = matches[0] if len(matches) == 1 else {}
        alternatives = []
        seen = {url_key(stream)}
        for candidate in current.get(identity, []):
            key = url_key(candidate)
            decision = candidate.get("decision")
            if key in seen or decision not in SAFE | REVIEW:
                continue
            seen.add(key)
            evidence = probes.get(key, {})
            alternatives.append({
                "stream_url": candidate.get("stream_url", ""),
                "decision": decision,
                "source": candidate.get("source", ""),
                "tested_on": candidate.get("tested_on", ""),
                "different_hostname": bool(hostname(candidate) and hostname(candidate) != hostname(stream)),
                "same_build_playable": evidence.get("success") if decision in SAFE else None,
            })
        alternatives.sort(key=lambda a: (a["decision"] not in SAFE,
                                          a["same_build_playable"] is not True,
                                          not a["different_hostname"], a["stream_url"]))
        streak = max(1, int(stream.get("consecutive_failures") or 0))
        retest = stream.get("manual_retest_recommended") is True or streak >= 3
        status = stream.get("probe_status") or stream.get("status") or "Unknown"
        http_status = stream.get("http_status")
        category = ("access_or_rate_limit" if http_status in (401, 403, 429)
                    else "repeated_failure" if retest else "recent_failure")
        queue.append({
            "channel": stream.get("channel", ""),
            "country": row_country(row) if row else stream.get("language_code", ""),
            "tvg_id": stream.get("tvg_id", ""),
            "stream_url": stream.get("stream_url", ""),
            "status": status, "http_status": http_status,
            "consecutive_failures": streak, "last_success_at": stream.get("last_success_at"),
            "classification": category, "manual_retest": retest,
            "identity_confirmed": bool(identity),
            "verified_alternatives": sum(a["decision"] in SAFE for a in alternatives),
            "review_alternatives": sum(a["decision"] in REVIEW for a in alternatives),
            "alternatives": alternatives,
            "action": ("Check authorization or provider availability; do not bypass restrictions."
                       if category == "access_or_rate_limit"
                       else "Retest exact feed in VLC and Samsung." if retest
                       else "Observe next scheduled check before changing verification."),
        })
    queue.sort(key=lambda x: (not x["manual_retest"], -x["consecutive_failures"],
                              x["country"], x["channel"].casefold()))
    streams = health.get("streams", [])
    # Exact-ID evidence is kept separate from historical name-only entries.
    prima = [{"channel": row.get("channel"), "tvg_id": row.get("tvg_id"),
              "decision": row.get("decision"), "current": truthy(row.get("in_playlist")),
              "stable": truthy(row.get("in_stable_playlist")), "tested_on": row.get("tested_on"),
              "identity": "exact" if normalize_tvg_id(row.get("tvg_id")) == "primacool.cz" else "name_only"}
             for row in rows if row_country(row) == "CZ" and (
                 normalize_tvg_id(row.get("tvg_id")) == "primacool.cz"
                 or (not row.get("tvg_id") and str(row.get("channel") or "").casefold() == "prima cool"))]
    return {"schema_version": 1, "advisory_only": True, "generated_at": health.get("generated_at"),
            "summary": {"actionable_failures": len(queue),
                        "manual_retests": sum(x["manual_retest"] for x in queue),
                        "with_verified_alternatives": sum(x["verified_alternatives"] > 0 for x in queue),
                        "with_review_alternatives": sum(x["review_alternatives"] > 0 for x in queue),
                        "manifest_quality_available": sum(bool(x.get("quality")) for x in streams),
                        "recovered_since_previous_check": sum(x.get("recovered_since_previous_check") is True for x in streams),
                        "failure_classifications": dict(Counter(x["classification"] for x in queue))},
            "prima_cool": prima, "queue": queue}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--public", type=Path, default=Path("public"))
    args = parser.parse_args()
    public = args.public
    with (public / "audit.csv").open(encoding="utf-8-sig", newline="") as handle:
        rows = list(csv.DictReader(handle))
    health = json.loads((public / "health.json").read_text(encoding="utf-8"))
    failover = json.loads((public / "same-build-health.json").read_text(encoding="utf-8"))
    report = recovery_report(rows, health, failover)
    (public / "stream-recovery.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    fields = ["country", "channel", "tvg_id", "stream_url", "status", "http_status",
              "consecutive_failures", "last_success_at", "classification", "manual_retest",
              "identity_confirmed", "verified_alternatives", "review_alternatives", "action"]
    with (public / "stream-retests.csv").open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        for item in report["queue"]:
            if item["manual_retest"]:
                writer.writerow(item)
    print("Stream recovery: " + json.dumps(report["summary"], sort_keys=True))


if __name__ == "__main__":
    main()
