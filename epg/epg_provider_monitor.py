"""Daily EPG provider observations and advisory recovery/backoff decisions."""
from __future__ import annotations

import json
import re
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urljoin

from epg.epg_continuity import download

MAX_DAYS = 30
GRAB_RESULT = re.compile(
    r"\[\d+/\d+\]\s+(\S+)\s+\([^)]*\)\s+-\s+(\S+)\s+-\s+.+?\s+\((\d+)\s+programs?\)",
    re.IGNORECASE,
)


def grab_observations(log):
    """Count reported grab results, independently of final selected mappings."""
    results = defaultdict(lambda: {"requests_reported": 0, "positive_results": 0,
                                  "channels": set(), "channels_positive": set()})
    for line in log.splitlines():
        match = GRAB_RESULT.search(line)
        if not match:
            continue
        provider, channel, count = match.groups()
        row = results[provider]
        row["requests_reported"] += 1
        row["channels"].add(channel)
        if int(count) > 0:
            row["positive_results"] += 1
            row["channels_positive"].add(channel)
    return {p: {"requests_reported": row["requests_reported"],
                "positive_results": row["positive_results"],
                "grabbed_channels": len(row["channels"]),
                "grabbed_channels_positive": len(row["channels_positive"])}
            for p, row in results.items()}


def observation_status(mapped, live, grabbed, positive):
    # A provider selected for zero final mappings may still have been grabbed.
    if grabbed and not positive and not live:
        return "no_live_data"
    if mapped and not live:
        return "no_live_data"
    if mapped and live < mapped:
        return "degraded"
    if mapped and live == mapped:
        return "healthy"
    return "grab_data_available" if positive else "not_observed"


def build_monitor(health, continuity, grab_log="", previous=None, *, now):
    previous = previous or {}
    day = now.astimezone(timezone.utc).date().isoformat()
    grabs = grab_observations(grab_log)
    final = continuity.get("providers") or {}
    health_providers = health.get("providers") or {}
    old_providers = previous.get("providers") or {}
    if not isinstance(old_providers, dict):
        old_providers = {}
    providers = {}
    for provider in sorted(set(final) | set(health_providers) | set(grabs) | set(old_providers)):
        fresh = final.get(provider) or {}
        old = old_providers.get(provider) or {}
        legacy = health_providers.get(provider) or {}
        grab = grabs.get(provider) or {}
        mapped = int(fresh.get("mapped", 0))
        live = int(fresh.get("live", 0))
        retained = int(fresh.get("retained", 0))
        requests = int(grab.get("requests_reported", 0))
        positive = int(grab.get("positive_results", 0))
        status = observation_status(mapped, live, requests, positive)
        errors = {str(code): int(count) for code, count in (legacy.get("http_errors") or {}).items()}
        current = {"date": day, "checked_at": now.isoformat(), "status": status,
                   "mapped": mapped, "live": live, "retained": retained,
                   "without_live": max(0, mapped-live),
                   "requests_reported": requests, "positive_results": positive,
                   "grabbed_channels": int(grab.get("grabbed_channels", 0)),
                   "grabbed_channels_positive": int(grab.get("grabbed_channels_positive", 0)),
                   "http_errors": errors}
        history = {}
        for row in old.get("history", []):
            if isinstance(row, dict) and re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(row.get("date", ""))) and row["date"] <= day:
                history[row["date"]] = row
        before = history.get(day) or (history[max(history)] if history else {})
        history[day] = current
        daily = [history[k] for k in sorted(history)[-MAX_DAYS:]]
        streak = 0
        for row in reversed(daily):
            if row.get("status") != "no_live_data":
                break
            streak += 1
        recovered = before.get("status") == "no_live_data" and status in {"healthy", "degraded", "grab_data_available"}
        if errors.get("401", 0) or errors.get("403", 0):
            action = "respect_access_restriction_review_source"
        elif errors.get("429", 0):
            action = "reduce_request_rate_review_retry_after"
        elif streak >= 3:
            action = "review_repeated_empty_results_reduce_optional_probes"
        elif status == "no_live_data":
            action = "investigate_empty_guide"
        elif status == "degraded":
            action = "review_missing_channels"
        elif status == "not_observed":
            action = "no_current_observation"
        else:
            action = "continue_normal_schedule"
        providers[provider] = {"current": current, "history": daily,
                               "consecutive_observed_days_without_live": streak,
                               "recovered_since_previous_observation": recovered,
                               "recommendation": action}
    summary = Counter(row["current"]["status"] for row in providers.values())
    summary["recoveries"] = sum(row["recovered_since_previous_observation"] for row in providers.values())
    summary["access_restriction_reviews"] = sum(row["recommendation"] == "respect_access_restriction_review_source" for row in providers.values())
    summary["rate_limit_reviews"] = sum(row["recommendation"] == "reduce_request_rate_review_retry_after" for row in providers.values())
    return {"schema_version": 1, "advisory_only": True, "checked_at": now.isoformat(),
            "history_retention_observations": MAX_DAYS,
            "summary": dict(summary), "providers": providers}


def main():
    public = Path("public")
    cfg = json.loads(Path("config.json").read_text(encoding="utf-8"))
    epg = cfg.get("epg") or {}
    if not epg.get("enabled"):
        return
    health = json.loads((public / "epg-health.json").read_text(encoding="utf-8"))
    continuity = json.loads((public / "epg-continuity.json").read_text(encoding="utf-8"))
    log_path = Path(".epg-grab.log")
    log = log_path.read_text(encoding="utf-8", errors="replace") if log_path.is_file() else ""
    old = {}
    source = "unavailable"
    try:
        url = urljoin(epg["public_url"], "epg-provider-monitor.json")
        old = json.loads(download(url))
        if not isinstance(old, dict) or old.get("schema_version") != 1:
            raise ValueError("Invalid previous provider monitor")
        source = "loaded"
    except (OSError, ValueError, KeyError) as exc:
        print(f"Previous EPG provider history unavailable: {exc}")
        old = {}
    report = build_monitor(health, continuity, log, old, now=datetime.now(timezone.utc))
    report["previous_history"] = source
    (public / "epg-provider-monitor.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("EPG provider monitor: " + json.dumps(report["summary"], sort_keys=True))
    for provider, row in report["providers"].items():
        print(f"- {provider}: {row['current']['status']}; {row['recommendation']}")


if __name__ == "__main__":
    main()
