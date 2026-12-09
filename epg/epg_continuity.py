"""Conservative continuity for published XMLTV data during provider outages."""
from __future__ import annotations

import argparse
import copy
import json
import re
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path
from urllib.parse import urljoin, urlsplit
from urllib.request import Request, urlopen

from epg.epg_prepare import read_playlist_tvg_ids
from epg.local_epg import recalculate_coverage

TRUSTED = {"exact", "external_exact_id", "external_explicit_alias",
           "external_explicit_cross_country_alias", "local_schedule_exact_id"}
STAMP = re.compile(r"^\d{14} [+-]\d{4}$")
MAX_BYTES = 32 * 1024 * 1024


def timestamp(value):
    if not STAMP.fullmatch(str(value or "")):
        return None
    try:
        return datetime.strptime(value, "%Y%m%d%H%M%S %z")
    except ValueError:
        return None


def valid_interval(node, now, horizon):
    start, stop = timestamp(node.get("start")), timestamp(node.get("stop"))
    return bool(start and stop and start < stop and stop > now
                and start < horizon and node.findtext("title", "").strip())


def mapping_key(item, country):
    if not country or item.get("match_type") not in TRUSTED:
        return None
    parts = (country, item.get("provider"), item.get("provider_xmltv_id"), item.get("match_type"))
    return parts if all(parts) else None


def unique_index(rows, field):
    grouped = defaultdict(list)
    for row in rows:
        key = row.get(field)
        if key:
            grouped[key].append(row)
    return {key: values[0] for key, values in grouped.items() if len(values) == 1}


def continuity(root, coverage, playlist_ids, previous_root, previous_coverage, *, now, future_days=7):
    """Only restore unexpired intervals for the exact same trusted mapping."""
    if root.tag != "tv":
        raise ValueError("Invalid current XMLTV root")
    horizon = now + timedelta(days=max(1, min(future_days, 7)))
    ids = set(playlist_ids)
    matched = unique_index(coverage.get("matched", []), "tvg_id")
    old_matched = unique_index(previous_coverage.get("matched", []), "tvg_id")
    countries = coverage.get("tvg_id_countries", {})
    old_countries = previous_coverage.get("tvg_id_countries", {})
    current_channels = unique_index(root.findall("channel"), "id")
    old_channels = unique_index(previous_root.findall("channel"), "id") if previous_root is not None else {}
    current = defaultdict(list)
    old = defaultdict(list)
    for node in root.findall("programme"):
        current[node.get("channel")].append(node)
    if previous_root is not None:
        for node in previous_root.findall("programme"):
            old[node.get("channel")].append(node)
    results, providers = [], defaultdict(Counter)
    for tvg_id in sorted(ids):
        item = matched.get(tvg_id)
        if item is None:
            continue
        provider = item.get("provider") or "unknown"
        counts = providers[provider]
        counts["mapped"] += 1
        existing = current[tvg_id]
        live = [node for node in existing if valid_interval(node, now, horizon)]
        retained = []
        reason = "live" if live else "no_unexpired_programmes"
        # Current usable data always wins. Never replace a changed mapping,
        # ambiguous channel, untrusted name match, or missing country.
        if not live and tvg_id in current_channels and tvg_id in old_channels and tvg_id in old_matched:
            current_key = mapping_key(item, countries.get(tvg_id))
            previous_key = mapping_key(old_matched[tvg_id], old_countries.get(tvg_id))
            if current_key and current_key == previous_key:
                candidates = [node for node in old[tvg_id] if valid_interval(node, now, horizon)]
                fingerprints = [(timestamp(n.get("start")), timestamp(n.get("stop")), n.findtext("title")) for n in candidates]
                # Reject duplicate or overlapping intervals; no schedule guessing.
                ordered = sorted(candidates, key=lambda n: timestamp(n.get("start")))
                if (len(set(fingerprints)) == len(fingerprints)
                    and all(timestamp(a.get("stop")) <= timestamp(b.get("start"))
                            for a, b in zip(ordered, ordered[1:]))):
                    retained = ordered
                if retained:
                    for node in existing:
                        root.remove(node)
                    for node in retained:
                        root.append(copy.deepcopy(node))
                    item["fresh_programmes"] = len(retained)
                    item["retained_from_previous"] = True
                    reason = "retained"
            else:
                reason = "mapping_changed_or_untrusted"
        counts[reason] += 1
        if reason not in ("live", "retained"):
            counts["without_unexpired"] += 1
        results.append({"tvg_id": tvg_id, "country": countries.get(tvg_id, ""),
                        "provider": provider, "status": reason,
                        "current_valid_programmes": len(live),
                        "retained_programmes": len(retained),
                        "expired_or_invalid_current": len(existing) - len(live)})
    recalculate_coverage(coverage, playlist_ids)
    summary = Counter({"live": 0, "retained": 0, "no_unexpired_programmes": 0,
                       "mapping_changed_or_untrusted": 0})
    summary.update(row["status"] for row in results)
    summary["unmapped_ids"] = len(ids) - len(results)
    summary["retained_programmes"] = sum(row["retained_programmes"] for row in results)
    coverage["continuity"] = {"checked_at": now.isoformat(), "retained_channels": summary["retained"]}
    return {"schema_version": 1, "checked_at": now.isoformat(), "summary": dict(summary),
            "providers": {p: dict(c) for p, c in sorted(providers.items())}, "channels": results}


def download(url):
    request = Request(url, headers={"User-Agent": "Tomas-IPTV-EPG/1.0", "Cache-Control": "no-cache"})
    with urlopen(request, timeout=15) as response:
        if urlsplit(response.geturl()).netloc != urlsplit(url).netloc:
            raise ValueError("Unexpected previous-guide redirect")
        raw = response.read(MAX_BYTES + 1)
    if len(raw) > MAX_BYTES:
        raise ValueError("Previous EPG snapshot exceeds size limit")
    return raw


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--public", type=Path, default=Path("public"))
    parser.add_argument("--config", type=Path, default=Path("config.json"))
    args = parser.parse_args()
    cfg = json.loads(args.config.read_text(encoding="utf-8"))
    epg = cfg.get("epg") or {}
    if not epg.get("enabled"):
        return
    public = args.public
    guide, coverage_path = public / "guide.xml", public / "epg-coverage.json"
    tree = ET.parse(guide)
    coverage = json.loads(coverage_path.read_text(encoding="utf-8"))
    old_root, old_coverage = None, {}
    state = "unavailable"
    try:
        url = epg["public_url"]
        if urlsplit(url).scheme != "https":
            raise ValueError("Published EPG must use HTTPS")
        old_coverage = json.loads(download(urljoin(url, "epg-coverage.json")))
        old_root = ET.fromstring(download(url))
        if old_root.tag != "tv" or not isinstance(old_coverage, dict):
            raise ValueError("Invalid published EPG snapshot")
        state = "loaded"
    except (OSError, ValueError, KeyError, ET.ParseError) as exc:
        print(f"WARNING: previous EPG unavailable: {exc}")
        old_root, old_coverage = None, {}
    report = continuity(tree.getroot(), coverage,
                        read_playlist_tvg_ids(public / "tv.m3u"),
                        old_root, old_coverage,
                        now=datetime.now(timezone.utc), future_days=int(epg.get("future_days") or 7))
    report["previous_snapshot"] = state
    if report["summary"].get("retained"):
        ET.indent(tree, space="  ")
        tree.write(guide, encoding="utf-8", xml_declaration=True)
        coverage_path.write_text(json.dumps(coverage, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (public / "epg-continuity.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("EPG continuity: " + json.dumps(report["summary"], sort_keys=True))


if __name__ == "__main__":
    main()
