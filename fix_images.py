"""Replace "Image N is missing from the available files" placeholders with real images.

For every content/<box>/index.md, finds placeholder lines that link to an
"Original image source", downloads that image into content/<box>/images/,
and replaces the line with a normal Markdown image embed.

Usage (from the repository root):
    python fix_images.py            # dry run: shows what would change
    python fix_images.py --apply    # downloads images and edits the notes

A backup (index.md.bak) is written next to each note before it is changed.
"""

import re
import sys
import urllib.request
from pathlib import Path

CONTENT = Path("content")
APPLY = "--apply" in sys.argv

# Matches a line mentioning "Image N is missing from the available files"
# together with a Markdown link, tolerating surrounding * or _ emphasis.
PLACEHOLDER = re.compile(
    r"^.*?Image\s+(\d+)\s+is missing from the available files.*?"
    r"\[[^\]]*\]\((https?://[^)\s]+)\).*$",
    re.IGNORECASE,
)

EXT_BY_TYPE = {
    "image/png": ".png",
    "image/jpeg": ".jpg",
    "image/jpg": ".jpg",
    "image/gif": ".gif",
    "image/webp": ".webp",
    "image/svg+xml": ".svg",
}


def download(url: str, dest_stem: Path) -> Path:
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        ctype = resp.headers.get_content_type()
        if not ctype.startswith("image/"):
            raise ValueError(f"not an image (Content-Type: {ctype})")
        data = resp.read()
    dest = dest_stem.with_suffix(EXT_BY_TYPE.get(ctype, ".png"))
    dest.write_bytes(data)
    return dest


def process(note: Path) -> tuple[int, int]:
    lines = note.read_text(encoding="utf-8").splitlines(keepends=True)
    images_dir = note.parent / "images"
    fixed = failed = 0
    out = []

    for line in lines:
        m = PLACEHOLDER.match(line.rstrip("\r\n"))
        if not m:
            out.append(line)
            continue

        num, url = int(m.group(1)), m.group(2)
        stem = images_dir / f"image-{num:02d}"
        print(f"  Image {num}: {url}")

        if not APPLY:
            out.append(line)
            continue

        try:
            images_dir.mkdir(exist_ok=True)
            saved = download(url, stem)
        except Exception as exc:  # keep the placeholder if download fails
            print(f"    FAILED ({exc}) - placeholder left unchanged")
            out.append(line)
            failed += 1
            continue

        newline = "\n" if line.endswith("\n") else ""
        out.append(f"![Screenshot {num}](images/{saved.name}){newline}")
        print(f"    saved {saved}")
        fixed += 1

    if APPLY and fixed:
        backup = note.with_suffix(".md.bak")
        backup.write_text("".join(lines), encoding="utf-8")
        note.write_text("".join(out), encoding="utf-8")

    return fixed, failed


def main() -> None:
    if not CONTENT.is_dir():
        sys.exit("Run this from the repository root (the folder containing content/).")

    print("APPLYING CHANGES" if APPLY else "DRY RUN - nothing will be changed")
    total_fixed = total_failed = 0
    for note in sorted(CONTENT.glob("*/index.md")):
        text = note.read_text(encoding="utf-8")
        if "is missing from the available files" not in text:
            continue
        print(f"\n{note}")
        fixed, failed = process(note)
        total_fixed += fixed
        total_failed += failed

    if APPLY:
        print(f"\nDone: {total_fixed} images restored, {total_failed} failed.")
        print("Delete the index.md.bak files once you have checked the result.")
    else:
        print("\nRe-run with --apply to download and replace.")


if __name__ == "__main__":
    main()
