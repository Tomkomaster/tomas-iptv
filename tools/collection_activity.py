"""Advisory changes between successive published stable collection snapshots."""
from __future__ import annotations

import json
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path
from urllib.parse import urljoin, urlsplit

from epg.epg_continuity import download

RETENTION_DAYS = 90
MAX_EVENTS = 5000


def scoped(country, tvg_id):
    return (str(country or "").strip().upper(), str(tvg_id or "").strip())


def snapshot(report, health, continuity):
    channels = report.get("channels")
    if not isinstance(channels, list):
        raise ValueError("Missing stable inventory")
    key_counts = Counter(row.get("key") for row in channels)
    id_counts = Counter(scoped(row.get("country_code"), row.get("tvg_id")) for row in channels)
    probes, schedules = defaultdict(list), defaultdict(list)
    for row in health.get("streams") or []:
        probes[scoped(row.get("language_code"), row.get("tvg_id"))].append(row)
    for row in continuity.get("channels") or []:
        schedules[scoped(row.get("country"), row.get("tvg_id"))].append(row)
    result = {}
    for row in channels:
        key = row.get("key")
        if not isinstance(key, str) or not key or key_counts[key] != 1:
            raise ValueError("Missing or duplicate logical channel key")
        country, tvg_id = scoped(row.get("country_code"), row.get("tvg_id"))
        identity = (country, tvg_id)
        unique = bool(country and tvg_id and id_counts[identity] == 1)
        stream = epg = "unknown"
        if unique:
            evidence = probes[identity]
            if any(p.get("success") is True for p in evidence):
                stream = "playable"
            elif evidence and all(p.get("actionable_failure") is True for p in evidence):
                stream = "actionable_failure"
            guide = schedules[identity]
            if len(guide) == 1:
                status = guide[0].get("status")
                if status in {"live", "retained"}:
                    epg = "available"
                elif status in {"no_unexpired_programmes", "mapping_changed_or_untrusted"}:
                    epg = "unavailable"
            elif not guide and isinstance(continuity.get("channels"), list):
                epg = "unavailable"
        result[key] = {"name": str(row.get("name") or key), "country": country,
                       "tvg_id": tvg_id, "stream": stream, "epg": epg,
                       "logo": bool(str(row.get("logo") or "").strip()) if "logo" in row else None}
    return result


def compare(current, previous, *, now):
    if now.tzinfo is None:
        raise ValueError("Expected timezone-aware timestamp")
    now = now.astimezone(timezone.utc)
    baseline = previous.get("channels") if isinstance(previous, dict) and previous.get("schema_version") == 1 else None
    if not isinstance(baseline, dict) or not all(isinstance(v, dict) for v in baseline.values()):
        baseline = None
    events = []
    def add(kind, key, row):
        events.append({"at": now.isoformat(), "kind": kind, "key": key,
                       "country": row.get("country", ""), "channel": row.get("name", key)})
    if baseline is not None:
        for key in sorted(current.keys() - baseline.keys()):
            add("channel_added", key, current[key])
        for key in sorted(baseline.keys() - current.keys()):
            add("channel_removed", key, baseline[key])
        for key in sorted(current.keys() & baseline.keys()):
            before, after = baseline[key], current[key]
            if before.get("logo") is False and after.get("logo") is True:
                add("logo_added", key, after)
            elif before.get("logo") is True and after.get("logo") is False:
                add("logo_removed", key, after)
            if (before.get("country"), before.get("tvg_id")) != (after.get("country"), after.get("tvg_id")):
                continue
            for field, positive, negative, gain, loss in [
                ("stream", "playable", "actionable_failure", "stream_recovered", "stream_degraded"),
                ("epg", "available", "unavailable", "epg_available", "epg_lost"),
            ]:
                if before.get(field) == negative and after.get(field) == positive:
                    add(gain, key, after)
                elif before.get(field) == positive and after.get(field) == negative:
                    add(loss, key, after)
    cutoff = now - timedelta(days=RETENTION_DAYS)
    retained = []
    for row in (previous.get("events") or []) if baseline is not None else []:
        try:
            stamp = datetime.fromisoformat(row["at"])
            if cutoff <= stamp <= now:
                retained.append(row)
        except (ValueError, TypeError, KeyError):
            continue
    all_events = sorted(retained + events, key=lambda row: (row["at"], row["kind"], row["key"]), reverse=True)
    return {"schema_version": 1, "checked_at": now.isoformat(),
            "baseline_available": baseline is not None, "retention_days": RETENTION_DAYS,
            "new_event_count": len(events), "channels": current, "events": all_events[:MAX_EVENTS]}


def main():
    public = Path("public")
    def read(name, required=False):
        path = public / name
        if not path.is_file() and not required:
            return {}
        return json.loads(path.read_text(encoding="utf-8"))
    cfg = json.loads(Path("config.json").read_text(encoding="utf-8"))
    previous = {}
    try:
        base = (cfg.get("health") or {}).get("previous_url") or (cfg.get("epg") or {}).get("public_url")
        if not base or urlsplit(base).scheme != "https":
            raise ValueError("No HTTPS published report address")
        previous = json.loads(download(urljoin(base, "collection-activity.json")))
    except (OSError, ValueError, KeyError) as exc:
        print(f"Previous activity snapshot unavailable: {exc}")
    result = compare(snapshot(read("report.json", True), read("health.json"), read("epg-continuity.json")),
                     previous, now=datetime.now(timezone.utc))
    (public / "collection-activity.json").write_text(json.dumps(result, indent=2, ensure_ascii=False)+"\n", encoding="utf-8")
    print(f"Collection activity: {result['new_event_count']} new events; baseline={result['baseline_available']}")


if __name__ == "__main__":
    main()
