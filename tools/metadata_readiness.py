"""Inventory stable-channel identity, programme and logo coverage without guessing."""
from __future__ import annotations

import csv
import json
from collections import Counter, defaultdict
from pathlib import Path

from tools.research_exports import normalize_name, normalize_tvg_id, row_country


def metadata_inventory(report, coverage=None, health=None):
    coverage = coverage or {}
    health = health or {}
    mapped = {str(row.get("tvg_id") or "") for row in coverage.get("matched", [])}
    empty = {str(row.get("tvg_id") or "") for row in health.get("mapped_without_programmes", [])}
    epg_known = bool(coverage) and bool(health)
    history = defaultdict(list)
    for row in (report.get("audit") or {}).get("channels", []):
        if not isinstance(row, dict):
            continue
        key = (row_country(row), normalize_name(row.get("channel")))
        tvg = str(row.get("tvg_id") or "").strip()
        if tvg and key[0] != "UNKNOWN" and key[1]:
            history[key].append(row)

    items = []
    countries = defaultdict(Counter)
    for row in report.get("channels", []):
        country = str(row.get("country_code") or "").upper()
        channel = str(row.get("name") or "")
        tvg = str(row.get("tvg_id") or "").strip()
        key = (country, normalize_name(channel))
        candidates = sorted({str(item["tvg_id"]) for item in history[key]},
                            key=str.casefold) if not tvg else []
        # The candidate is only an identity research lead, not permission to
        # modify the playlist or copy EPG data by name.
        status = ("missing_id" if not tvg else "not_assessed" if not epg_known else
                  "unmapped" if tvg not in mapped else
                  "mapped_empty" if tvg in empty else "programmes_present")
        logo = str(row.get("logo") or "").strip()
        quality = str(row.get("logo_quality") or "Missing")
        item = {"country": country, "channel": channel, "tvg_id": tvg,
                "canonical_id": row.get("canonical_id", ""),
                "epg_status": status, "logo_status": quality if logo else "Missing",
                "historical_id_candidates": candidates}
        items.append(item)
        counts = countries[country]
        counts["channels"] += 1
        counts[status] += 1
        counts["with_logo" if logo else "missing_logo"] += 1
        if not tvg and len({normalize_tvg_id(x) for x in candidates}) == 1:
            counts["unique_name_id_leads"] += 1
    items.sort(key=lambda x: (x["country"], x["channel"].casefold()))
    summary = Counter()
    for counts in countries.values():
        summary.update(counts)
    return {"schema_version": 1, "advisory_only": True, "generated_at": report.get("generated_at"),
            "epg_assessed": epg_known, "summary": dict(summary),
            "countries": {key: dict(value) for key, value in sorted(countries.items())},
            "channels": items}


def main():
    public = Path("public")
    def load(name):
        path = public / name
        return json.loads(path.read_text(encoding="utf-8")) if path.is_file() else {}
    report = metadata_inventory(load("report.json"), load("epg-coverage.json"), load("epg-health.json"))
    (public / "metadata-readiness.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    fields = ["country", "channel", "tvg_id", "canonical_id", "epg_status", "logo_status", "historical_id_candidates"]
    with (public / "metadata-review.csv").open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        for item in report["channels"]:
            if item["epg_status"] != "programmes_present" or item["logo_status"] == "Missing":
                writer.writerow({**item, "historical_id_candidates": "; ".join(item["historical_id_candidates"])})
    print("Metadata readiness: " + json.dumps(report["summary"], sort_keys=True))
    print("Missing-ID research leads: " + json.dumps([
        [x["country"], x["channel"], x["historical_id_candidates"]]
        for x in report["channels"] if not x["tvg_id"]], ensure_ascii=False))
    print("Missing logos: " + json.dumps([
        [x["country"], x["channel"], x["tvg_id"]]
        for x in report["channels"] if x["logo_status"] == "Missing"], ensure_ascii=False))


if __name__ == "__main__":
    main()
