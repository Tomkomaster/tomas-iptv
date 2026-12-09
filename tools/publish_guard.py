"""Protect the published stable playlists against accidental large losses."""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import re
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import Request, urlopen

PUBLIC_BASE = "https://tomkomaster.github.io/tomas-iptv/"
MIN_RETAINED = 0.80
MAX_BYTES = 16 * 1024 * 1024


def count_entries(text: str) -> int:
    lines = [line.strip() for line in text.lstrip("\ufeff").splitlines() if line.strip()]
    if not lines or not re.match(r"^#EXTM3U(?:\s|$)", lines[0]):
        raise ValueError("Missing M3U header")
    count = 0
    pending = False
    for line in lines[1:]:
        if line.startswith("#EXTINF:"):
            if pending:
                raise ValueError("Missing stream URL after EXTINF")
            pending = True
        elif not line.startswith("#"):
            if not pending or not re.match(r"^[A-Za-z][A-Za-z0-9+.-]*://\S+$", line):
                raise ValueError("Unexpected or invalid stream URL")
            count += 1
            pending = False
    if pending:
        raise ValueError("Missing final stream URL")
    return count


def stable_paths(config: dict) -> list[str]:
    outputs = [config["output"], *config["country_outputs"].values(),
               *config["language_outputs"].values()]
    paths = []
    for output in outputs:
        path = Path(output)
        if path.is_absolute() or path.suffix != ".m3u" or ".." in path.parts:
            raise ValueError("Invalid stable playlist path")
        relative = path.relative_to("public").as_posix()
        if relative not in paths:
            paths.append(relative)
    return paths


def fetch_previous(relative: str) -> str:
    error = None
    for _ in range(3):
        try:
            request = Request(PUBLIC_BASE + relative, headers={"Cache-Control": "no-cache",
                                                               "User-Agent": "TomasIPTV-PublishGuard"})
            with urlopen(request, timeout=15) as response:
                data = response.read(MAX_BYTES + 1)
            if len(data) > MAX_BYTES:
                raise ValueError("Previous playlist exceeds size limit")
            return data.decode("utf-8-sig")
        except (OSError, ValueError) as exc:
            error = exc
    raise ValueError(f"Unable to read previous published playlist: {relative}") from error


def validate(config: dict, public: Path, previous=fetch_previous) -> dict:
    paths = stable_paths(config)
    result = {}
    errors = []
    with ThreadPoolExecutor(max_workers=4) as pool:
        futures = {path: pool.submit(previous, path) for path in paths}
        for path in paths:
            try:
                raw = (public / path).read_bytes()
                current = count_entries(raw.decode("utf-8-sig"))
                prior = count_entries(futures[path].result())
                minimum = max(1, math.ceil(prior * MIN_RETAINED))
                result[path] = {"previous": prior, "current": current, "minimum": minimum,
                                "sha256": hashlib.sha256(raw).hexdigest()}
                if current < minimum:
                    errors.append(f"{path}: {current} entries; minimum {minimum} (previous {prior})")
            except (OSError, ValueError) as exc:
                errors.append(f"{path}: {exc}")
    return {"schema_version": 1, "checked_at": datetime.now(timezone.utc).isoformat(),
            "commit": os.environ.get("GITHUB_SHA", ""), "run_id": os.environ.get("GITHUB_RUN_ID", ""),
            "minimum_retained_fraction": MIN_RETAINED, "passed": not errors,
            "playlists": result, "errors": errors}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, default=Path("config.json"))
    parser.add_argument("--public", type=Path, default=Path("public"))
    args = parser.parse_args()
    report = validate(json.loads(args.config.read_text(encoding="utf-8")), args.public)
    lines = ["## Stable playlist publishing guard", "",
             "| Playlist | Previous | Current | Minimum |", "|---|---:|---:|---:|"]
    for path, counts in report["playlists"].items():
        lines.append(f"| {path} | {counts['previous']} | {counts['current']} | {counts['minimum']} |")
    lines += ["", "PASS" if report["passed"] else "FAIL — deployment blocked."]
    lines += [f"- {error}" for error in report["errors"]]
    summary = "\n".join(lines) + "\n"
    print(summary)
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as handle:
            handle.write(summary)
    if not report["passed"]:
        raise SystemExit(1)
    (args.public / "publish-guard.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
