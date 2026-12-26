"""Insert owner-tested LAN gateway entries into the household playlist in country/name order."""
from pathlib import Path
import re

from iptv.channel_identity import normalize_text, strip_custom_prefix, strip_display_annotations
from iptv.source_loader import ATTR_RE, split_extinf

ROOT = Path(__file__).resolve().parents[1]
HEADER = re.compile(r'^#EXTM3U(?:\s.*)?$')
ENTRY = re.compile(r'^#EXTINF:-1 group-title="(Hungary|Slovakia|Czechia) \| (General|Regional)",\[(HU|SK|CZ) TV\] (.+)$')
URL = re.compile(r'^http://192\.168\.100\.231:8790/stream/yt-[a-z0-9-]+\.ts$')
COUNTRY_CODES = {"Hungary": "HU", "Slovakia": "SK", "Czechia": "CZ"}


def entry_key(info: str) -> tuple[str, str] | None:
    metadata, name = split_extinf(info)
    attrs = {key.lower(): value for key, value in ATTR_RE.findall(metadata)}
    group = attrs.get("group-title", "")
    if " | " not in group:
        return None
    country = group.split(" | ", 1)[0]
    base_name = strip_display_annotations(strip_custom_prefix(name))
    base_name = re.sub(r"\s+Feed\s+\d+$", "", base_name, flags=re.IGNORECASE)
    return normalize_text(country), normalize_text(base_name)


def merge(main: str, overlay: str) -> str:
    main_lines = main.splitlines(keepends=True)
    if not main_lines or not HEADER.fullmatch(main_lines[0].rstrip("\r\n")):
        raise ValueError("Invalid main M3U header")
    lines = overlay.rstrip("\r\n").splitlines()
    if not lines or lines[0] != "#EXTM3U" or len(lines) < 3 or (len(lines) - 1) % 2:
        raise ValueError("Invalid household overlay structure")
    seen = set()
    existing = {line.strip() for line in main_lines}
    additions = []
    for i in range(1, len(lines), 2):
        info, url = lines[i:i+2]
        match = ENTRY.fullmatch(info)
        if not match or COUNTRY_CODES[match[1]] != match[3] or not URL.fullmatch(url):
            raise ValueError("Invalid household entry: " + info)
        if url in seen:
            raise ValueError("Duplicate gateway URL: " + url)
        seen.add(url)
        if url not in existing:
            additions.append((entry_key(info), info, url))
    if not additions:
        return main

    # Insert relative to the existing stable country/name order. Do not reorder
    # or rewrite any of the original entries, directives, comments or EPG data.
    # Temporary TV trials stay at the end.
    anchors = []
    end = len(main_lines)
    for i, line in enumerate(main_lines):
        if not line.startswith("#EXTINF:"):
            continue
        key = entry_key(line)
        if key is not None:
            anchors.append((i, key))
        elif 'group-title="TV Testing"' in line:
            end = i
            break

    newline = "\r\n" if main_lines[0].endswith("\r\n") else "\n"
    insertions = {}
    for key, info, url in sorted(additions):
        pos = next((i for i, anchor_key in anchors if anchor_key > key), end)
        insertions.setdefault(pos, []).append(info + newline + url + newline + newline)

    result = []
    for i in range(len(main_lines) + 1):
        if i in insertions:
            if result and not result[-1].endswith("\n"):
                result.append(newline)
            result.extend(insertions[i])
        if i < len(main_lines):
            result.append(main_lines[i])
    return "".join(result)


def main() -> None:
    public = ROOT / "public"
    source = (public / "tv.m3u").read_bytes().decode("utf-8")
    overlay = (ROOT / "data" / "household_gateway.m3u").read_text(encoding="utf-8")
    merged = merge(source, overlay)
    destination = public / "household.m3u"
    temporary = destination.with_suffix(".tmp")
    temporary.write_bytes(merged.encode("utf-8"))
    temporary.replace(destination)
    print(f"Household playlist: {merged.count('#EXTINF:') - source.count('#EXTINF:')} gateway entries added")


if __name__ == "__main__":
    main()
