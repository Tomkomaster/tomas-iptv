"""Append owner-tested LAN gateway entries without changing the public playlist."""
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
HEADER = re.compile(r'^#EXTM3U(?:\s.*)?$')
ENTRY = re.compile(r'^#EXTINF:-1 group-title="Home Gateway - (?:Hungary|Slovakia|Czechia)",[^\r\n]+$')
URL = re.compile(r'^http://192\.168\.100\.231:8790/stream/yt-[a-z0-9-]+\.ts$')


def merge(main: str, overlay: str) -> str:
    main_lines = main.splitlines()
    if not main_lines or not HEADER.fullmatch(main_lines[0]):
        raise ValueError("Invalid main M3U header")
    lines = overlay.rstrip('\r\n').splitlines()
    if not lines or lines[0] != "#EXTM3U" or len(lines) < 3 or (len(lines) - 1) % 2:
        raise ValueError("Invalid household overlay structure")
    seen = set()
    existing = set(line.strip() for line in main_lines)
    additions = []
    for i in range(1, len(lines), 2):
        info, url = lines[i:i+2]
        if not ENTRY.fullmatch(info) or not URL.fullmatch(url):
            raise ValueError("Invalid household entry: " + info)
        if url in seen:
            raise ValueError("Duplicate gateway URL: " + url)
        seen.add(url)
        if url not in existing:
            additions.extend((info, url))
    if not additions:
        return main
    separator = "" if main.endswith("\n") else "\n"
    return main + separator + "\n".join(additions) + "\n"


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
