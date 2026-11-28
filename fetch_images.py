"""Download images listed in images/SOURCES.json files.

Pieces imported from Medium keep their image addresses in
<folder>/<slug>/images/SOURCES.json. This script downloads any listed image
that is not already in that images/ folder. Existing files are never replaced.

Run from the repository root:
    python fetch_images.py
"""

import json
import sys
import urllib.request
from pathlib import Path

FOLDERS = ["content", "documentation", "reflections"]


def download(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        if not resp.headers.get_content_type().startswith("image/"):
            raise ValueError("not an image")
        return resp.read()


def main() -> None:
    if not Path("build.py").is_file():
        sys.exit("Run this from the repository root (the folder containing build.py).")
    fetched = failed = present = 0
    for folder in FOLDERS:
        for sources in sorted(Path(folder).glob("*/images/SOURCES.json")):
            for item in json.loads(sources.read_text(encoding="utf-8")):
                target = sources.parent / item["file"]
                if target.exists():
                    present += 1
                    continue
                url = item["url"]
                try:
                    try:
                        data = download(url)
                    except Exception:
                        # Fall back to the smaller size Medium always provides.
                        data = download(url.replace("/max/1600/", "/max/800/"))
                    target.write_bytes(data)
                    print(f"saved  {target}")
                    fetched += 1
                except Exception as exc:
                    print(f"FAILED {target}: {exc}")
                    failed += 1
    print(f"\n{fetched} downloaded, {present} already present, {failed} failed.")


if __name__ == "__main__":
    main()
