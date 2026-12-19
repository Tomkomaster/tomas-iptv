"""Main-playlist-only, owner-approved temporary TV playback trials.

These are deliberately outside stable selection, failover and stable reporting:
neither pending nor passed PC playback is TV approval, and an alternative
must not displace a stable feed.
"""
from __future__ import annotations

from iptv.audit import audit_excluded
from iptv.channel_identity import canonical_stream_url
from iptv.playback_status import normalize_test_status
from iptv.stable_selection import stable_block_reason


def select_main_playlist_tv_trials(test_entries, stable_entries, cfg):
    """Append exact approved TV-untested feeds with pending or passed PC tests."""
    approved = (cfg.get("stable_playlist", {}).get("main_playlist_tv_trials") or {})
    allowlist = approved.get("feeds") or []
    stable_urls = {canonical_stream_url(e["url"]) for e in stable_entries}
    candidates = {}
    for entry in test_entries:
        candidates.setdefault(str(entry.get("url") or "").strip(), []).append(entry)

    selected = []
    skipped = []
    active = []
    used = set(stable_urls)
    for trial in allowlist:
        url = str(trial.get("stream_url") or "").strip()
        country = str(trial.get("playlist_country_code") or "").strip().upper()
        tvg_id = str(trial.get("tvg_id") or "").strip()
        label = str(trial.get("label") or "").strip()
        key = canonical_stream_url(url)
        matches = candidates.get(url, [])
        reason = ""
        if not (url and country and label):
            reason = "Incomplete exact trial identity"
        elif key in used:
            reason = "Already published or duplicate trial"
        elif len(matches) != 1:
            reason = "Current source missing or ambiguous"
        else:
            entry = matches[0]
            audit = entry.get("_audit") or {}
            source_country = str(entry.get("source_country_code") or entry.get("country_code") or "").upper()
            if (
                str(entry.get("tvg_id") or "").strip() != tvg_id
                or source_country != country
                or str(audit.get("stream_url") or "").strip() != url
                or str(audit.get("playlist_country_code") or "").strip().upper() != country
                or str(audit.get("tvg_id") or "").strip() != tvg_id
            ):
                reason = "Exact source/audit identity mismatch"
            elif audit_excluded(audit) or entry.get("_decision") != "Needs review":
                reason = "Manual audit no longer permits a pending trial"
            elif normalize_test_status(str(audit.get("vlc") or "")) not in {"not_tested", "works", "works_with_warning"}:
                reason = "PC playback failed or requires review"
            elif normalize_test_status(str(audit.get("samsung") or "")) != "not_tested":
                reason = "TV result already recorded"
            else:
                reason = stable_block_reason(entry, cfg)
        if reason:
            skipped.append({**trial, "reason": reason})
            continue

        # Preserve source URL, TVG ID, logo and EPG identity. Use the exact
        # owner-facing label from the test batch, independent of feed renumbering.
        published = dict(entry)
        country = str(entry.get("country_code") or country).upper()
        published["published_name"] = f"[{country} ?] {label} [TV TEST]"
        published["group_title"] = "TV Testing"
        published["_main_playlist_tv_trial"] = True
        selected.append(published)
        used.add(key)
        active.append({**trial, "playlist_name": f"[{country}] {label} [TV TEST]", "group_title": "TV Testing"})

    report = {
        "approved_on": approved.get("approved_on"),
        "scope": "tv.m3u only; not TV verified or part of the stable channel inventory",
        "summary": {"requested": len(allowlist), "active": len(active), "skipped": len(skipped)},
        "active": active,
        "skipped": skipped,
    }
    return selected, report
