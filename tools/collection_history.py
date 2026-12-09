"""Daily snapshots of published collection statistics; no stream identities or URLs."""
from __future__ import annotations

import argparse
import json
from collections import Counter
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from urllib.parse import urljoin, urlsplit

from epg.epg_continuity import download

DAYS = 365


def count(value):
    return value if type(value) is int and value >= 0 else None


def ratio(n, d):
    n, d = count(n), count(d)
    return {"n": n, "d": d} if n is not None and d is not None and n <= d else None


def snapshot(report, logo, health, epg, continuity, monitor, *, now):
    if now.tzinfo is None:
        raise ValueError("Snapshot requires timezone-aware time")
    now = now.astimezone(timezone.utc)
    channels = report.get("channels")
    if not isinstance(channels, list):
        raise ValueError("Stable channel inventory is unavailable")
    summary = logo.get("summary") or {}
    hs = health.get("summary") or {}
    epg_counts = epg.get("countries") or {}
    by_country = Counter(str(row.get("country_code") or "UNKNOWN") for row in channels)
    probes = health.get("streams")
    probe_counts = Counter()
    successes = Counter()
    if isinstance(probes, list):
        for row in probes:
            country = str(row.get("language_code") or "UNKNOWN")
            probe_counts[country] += 1
            if row.get("success") is True:
                successes[country] += 1
    fresh_rows = continuity.get("channels")
    fresh = Counter()
    retained = Counter()
    if isinstance(fresh_rows, list):
        for row in fresh_rows:
            country = str(row.get("country") or "UNKNOWN")
            if row.get("status") == "live":
                fresh[country] += 1
            elif row.get("status") == "retained":
                retained[country] += 1
    countries = {}
    for country, total in sorted(by_country.items()):
        ls = (logo.get("countries") or {}).get(country) or {}
        es = epg_counts.get(country) or {}
        countries[country] = {
            "stable_channels": total,
            "streams": ratio(successes[country], probe_counts[country]) if isinstance(probes, list) and probe_counts[country] else None,
            "epg": ratio(es.get("channels_with_programmes"), es.get("playlist_tvg_ids")),
            "fresh_epg": ratio(fresh[country] + retained[country], es.get("playlist_tvg_ids")) if isinstance(fresh_rows, list) else None,
            "logos": ratio(ls.get("with_logo"), ls.get("stable_logical_channels")),
        }
    providers = {}
    for name, row in (monitor.get("providers") or {}).items():
        current = row.get("current") or {}
        providers[name] = {"status": current.get("status"), "live": count(current.get("live")),
                           "mapped": count(current.get("mapped")), "retained": count(current.get("retained"))}
    return {
        "date": now.date().isoformat(), "checked_at": now.isoformat(),
        "stable_channels": len(channels),
        "streams": ratio(hs.get("playable"), hs.get("total")),
        "epg": ratio(epg.get("channels_with_programmes"), epg.get("playlist_tvg_ids")),
        "fresh_epg": ratio(sum(fresh.values()) + sum(retained.values()), epg.get("playlist_tvg_ids")) if isinstance(fresh_rows, list) else None,
        "logos": ratio(summary.get("with_logo"), summary.get("stable_logical_channels")),
        "countries": countries, "providers": providers,
    }


def history(current, previous):
    today = date.fromisoformat(current["date"])
    cutoff = today - timedelta(days=DAYS-1)
    rows = {}
    if isinstance(previous, dict) and previous.get("schema_version") == 1:
        for row in previous.get("days", []):
            if not isinstance(row, dict):
                continue
            try:
                day = date.fromisoformat(row["date"])
            except (KeyError, TypeError, ValueError):
                continue
            if cutoff <= day <= today:
                rows[day.isoformat()] = row
    rows[current["date"]] = current
    return {"schema_version": 1, "retention_days": DAYS, "day_timezone": "UTC",
            "days": [rows[key] for key in sorted(rows)]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--public", type=Path, default=Path("public"))
    parser.add_argument("--config", type=Path, default=Path("config.json"))
    parser.add_argument("--no-previous", action="store_true")
    args = parser.parse_args()
    def read(name, required=False):
        path = args.public / name
        if not path.is_file() and not required:
            return {}
        value = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(value, dict):
            raise ValueError(f"Invalid report: {name}")
        return value
    current = snapshot(read("report.json", True), read("logo-quality.json"), read("health.json"),
                       read("epg-health.json"), read("epg-continuity.json"), read("epg-provider-monitor.json"),
                       now=datetime.now(timezone.utc))
    previous, state = {}, "not_requested"
    if not args.no_previous:
        state = "unavailable"
        try:
            cfg = json.loads(args.config.read_text(encoding="utf-8"))
            base = (cfg.get("health") or {}).get("previous_url") or (cfg.get("epg") or {}).get("public_url")
            if not base or urlsplit(base).scheme != "https":
                raise ValueError("No HTTPS published report address")
            previous = json.loads(download(urljoin(base, "collection-history.json")))
            if not isinstance(previous, dict) or previous.get("schema_version") != 1 or not isinstance(previous.get("days"), list):
                raise ValueError("Invalid previous history")
            state = "loaded"
        except (OSError, ValueError, KeyError) as exc:
            print(f"Previous collection history unavailable: {exc}")
            previous = {}
    result = history(current, previous)
    result["previous_history"] = state
    (args.public / "collection-history.json").write_text(json.dumps(result, indent=2, ensure_ascii=False)+"\n", encoding="utf-8")
    print(f"Collection history: {len(result['days'])} daily snapshots; previous={state}")


if __name__ == "__main__":
    main()
