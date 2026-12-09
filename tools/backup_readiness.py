"""Inventory backup-feed readiness without changing verification decisions."""
from __future__ import annotations

import csv
import json
from collections import Counter, defaultdict
from pathlib import Path

from tools.healthcheck import canonical_stream_url
from tools.research_exports import channel_key, normalize_tvg_id, row_country, truthy
from tools.stream_recovery import SAFE, REVIEW, hostname


def identity(row):
    if row_country(row) == "UNKNOWN" or not normalize_tvg_id(row.get("tvg_id")):
        return None
    return channel_key(row)


def url_key(row):
    return canonical_stream_url(str(row.get("stream_url") or ""))


def backup_inventory(rows, health, failover):
    """Treat a matching name alone as insufficient evidence of an alternative."""
    by_url = defaultdict(list)
    by_identity = defaultdict(list)
    stable = defaultdict(list)
    for row in rows:
        key = url_key(row)
        if not key:
            continue
        by_url[key].append(row)
        if truthy(row.get("in_stable_playlist")):
            stable[key].append(row)
        if identity(row) and truthy(row.get("in_playlist")):
            by_identity[identity(row)].append(row)
    health_rows = {url_key(row): row for row in health.get("streams", [])}
    probes = defaultdict(list)
    for row in failover.get("streams", []):
        if row.get("usable_evidence") is True and row.get("decision") in SAFE:
            probes[url_key(row)].append(row)

    inventory = []
    testing = []
    for key, primary_rows in stable.items():
        primary = primary_rows[0]
        identities = {identity(row) for row in primary_rows}
        confirmed = len(identities) == 1 and None not in identities
        group = identity(primary) if confirmed else None
        health_row = health_rows.get(key, {})
        alternatives = []
        seen = {key}
        for row in by_identity.get(group, []):
            other = url_key(row)
            if other in seen:
                continue
            seen.add(other)
            # Multiple conflicting current audit records are not a safe candidate.
            same_url = [item for item in by_url[other] if truthy(item.get("in_playlist"))]
            if any(truthy(item.get("exclude_from_playlist")) or
                   identity(item) != group or item.get("decision") != row.get("decision")
                   for item in same_url):
                continue
            decision = row.get("decision")
            if decision not in SAFE | REVIEW:
                continue
            different_host = bool(hostname(primary) and hostname(row) and
                                  hostname(primary).casefold() != hostname(row).casefold())
            output_country = str(row.get("output_country_code") or row_country(row)).upper()
            matching_probes = [p for p in probes[other]
                               if str(p.get("country_code") or "").upper() == output_country
                               and normalize_tvg_id(p.get("tvg_id")) == normalize_tvg_id(row.get("tvg_id"))]
            playable = any(p.get("success") is True for p in matching_probes)
            alternatives.append({"stream_url": row.get("stream_url", ""), "decision": decision,
                                 "source": row.get("source", ""), "tested_on": row.get("tested_on", ""),
                                 "different_hostname": different_host,
                                 "verified_probe_playable": decision in SAFE and playable})
        verified = [row for row in alternatives if row["decision"] in SAFE]
        review = [row for row in alternatives if row["decision"] in REVIEW]
        diverse = [row for row in verified if row["different_hostname"]]
        state = ("identity_review" if not confirmed else
                 "verified_different_hostname" if diverse else
                 "verified_same_hostname" if verified else
                 "needs_candidate_testing" if review else "no_current_alternative")
        item = {"country": row_country(primary), "channel": primary.get("channel", ""),
                "tvg_id": primary.get("tvg_id", ""), "primary_url": primary.get("stream_url", ""),
                "primary_health": health_row.get("status", "Not checked"),
                "primary_actionable_failure": health_row.get("actionable_failure") is True,
                "manual_retest": health_row.get("manual_retest_recommended") is True,
                "state": state, "verified_alternatives": len(verified),
                "different_hostname_verified": len(diverse),
                "playable_verified_alternatives": sum(row["verified_probe_playable"] for row in verified),
                "review_alternatives": len(review), "alternatives": alternatives}
        inventory.append(item)
        if not verified:
            for candidate in review:
                testing.append({"country": item["country"], "channel": item["channel"],
                                "tvg_id": item["tvg_id"], "primary_url": item["primary_url"],
                                "primary_actionable_failure": item["primary_actionable_failure"],
                                "manual_retest": item["manual_retest"], **candidate})
    inventory.sort(key=lambda x: (not x["primary_actionable_failure"], x["verified_alternatives"] > 0,
                                  x["country"], x["channel"].casefold()))
    testing.sort(key=lambda x: (not x["manual_retest"], not x["primary_actionable_failure"],
                                not x["different_hostname"], x["country"], x["channel"].casefold()))
    return {"schema_version": 1, "advisory_only": True, "generated_at": health.get("generated_at"),
            "summary": {"stable_primary_urls": len(inventory),
                        "with_verified_alternative": sum(x["verified_alternatives"] > 0 for x in inventory),
                        "with_different_hostname_verified": sum(x["different_hostname_verified"] > 0 for x in inventory),
                        "with_playable_verified_alternative": sum(x["playable_verified_alternatives"] > 0 for x in inventory),
                        "candidate_tests": len(testing), "states": dict(Counter(x["state"] for x in inventory))},
            "inventory": inventory, "candidate_tests": testing}


def write_csv(path, rows, fields):
    with path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def main():
    public = Path("public")
    with (public / "audit.csv").open(encoding="utf-8-sig", newline="") as handle:
        rows = list(csv.DictReader(handle))
    health = json.loads((public / "health.json").read_text(encoding="utf-8"))
    failover = json.loads((public / "same-build-health.json").read_text(encoding="utf-8"))
    report = backup_inventory(rows, health, failover)
    (public / "backup-readiness.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    write_csv(public / "backup-candidate-tests.csv", report["candidate_tests"],
              ["country", "channel", "tvg_id", "primary_url", "primary_actionable_failure",
               "manual_retest", "stream_url", "decision", "source", "tested_on", "different_hostname"])
    print("Backup readiness: " + json.dumps(report["summary"], sort_keys=True))


if __name__ == "__main__":
    main()
