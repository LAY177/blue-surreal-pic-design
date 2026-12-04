#!/usr/bin/env python3
"""Re-download the 50 research sample covers from the URLs recorded in
references/research/00-search-raw.json.

The covers are other people's posts on Xiaohongshu, so they are NOT shipped in
this repository (see .gitignore). This script rebuilds the local sample set so
that `analyze_covers.py` / `analyze_composition.py` stay reproducible for anyone
who clones the repo.

Usage:
  python3 scripts/fetch_covers.py               # skip files already on disk
  python3 scripts/fetch_covers.py --force       # re-download everything
  python3 scripts/fetch_covers.py --limit 10    # first 10 only

Notes:
  - Files are written as NN.img (no extension) because the CDN serves webp/jpg
    interchangeably; Pillow sniffs the real format.
  - Some URLs expire. Failures are reported per index and are not fatal; the
    statistics in references/research/*.json are already committed and do not
    depend on this script having run.
"""
import argparse
import json
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "references" / "research" / "00-search-raw.json"
OUT = ROOT / "references" / "sources" / "covers"

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/124.0 Safari/537.36"
    ),
    "Referer": "https://www.xiaohongshu.com/",
}


def fetch(item, force=False):
    dst = OUT / f"{item['i']:02d}.img"
    if dst.exists() and dst.stat().st_size > 2000 and not force:
        return item["i"], "skip"
    url = item.get("cover") or ""
    if not url:
        return item["i"], "no-url"
    req = urllib.request.Request(url, headers=HEADERS)
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            dst.write_bytes(r.read())
        return item["i"], f"{dst.stat().st_size // 1024}KB"
    except Exception as exc:  # expired URL, 403, network — all non-fatal
        return item["i"], f"ERR {str(exc)[:60]}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--force", action="store_true", help="re-download existing files")
    ap.add_argument("--limit", type=int, default=0, help="only the first N samples")
    args = ap.parse_args()

    if not RAW.exists():
        raise SystemExit(f"missing {RAW}")
    items = json.loads(RAW.read_text())
    if args.limit:
        items = items[: args.limit]

    OUT.mkdir(parents=True, exist_ok=True)
    ok = err = 0
    with ThreadPoolExecutor(max_workers=8) as pool:
        for idx, status in pool.map(lambda it: fetch(it, args.force), items):
            print(f"{idx:02d} {status}")
            if status.startswith("ERR") or status in ("no-url",):
                err += 1
            else:
                ok += 1
    print(f"\n{ok} ok / {err} failed / {len(items)} total")
    if ok:
        print("next: python3 scripts/analyze_covers.py")


if __name__ == "__main__":
    main()
