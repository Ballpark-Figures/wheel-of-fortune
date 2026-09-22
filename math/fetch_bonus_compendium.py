#!/usr/bin/env python3
"""Recover the Wheel of Fortune Bonus Puzzle Compendium from the Wayback Machine.

The original lived on Angelfire, which Lycos SHUT DOWN in April 2026 with all user
content purged (sites were already erroring from January 2026). The Wayback Machine
holds the only surviving copy. It matters because, unlike the puzzle compendiums, it
records the LETTERS THE CONTESTANT PICKED in the bonus round, not just the answer.

Coverage in the archive: 183 month pages across 24 years, dense for 2002-2015 where
each season has all ten broadcast months (Sept-June).

Writes raw HTML to math/data/local/bonus_compendium/ (regenerable, gitignored).

Usage:
    python3 math/fetch_bonus_compendium.py
    python3 math/fetch_bonus_compendium.py --limit 5
"""

import argparse
import json
import pathlib
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

CDX = ("https://web.archive.org/cdx/search/cdx"
       "?url=angelfire.com/mi4/malldirectories/wheel*"
       "&output=text&fl=timestamp,original,statuscode"
       "&filter=statuscode:200&collapse=urlkey")
SNAPSHOT = "https://web.archive.org/web/{ts}id_/{url}"   # id_ = raw, no toolbar
DELAY_S = 2.0          # the Wayback Machine throttles hard; do not crowd it
RETRIES = 3

OUT = pathlib.Path(__file__).resolve().parent / "data" / "local" / "bonus_compendium"
PAGE_RE = re.compile(r"/wheel/(\d{4})/([a-z]+)\.html$")


def get(url, timeout=90):
    for attempt in range(RETRIES):
        try:
            req = urllib.request.Request(
                url, headers={"User-Agent": "ballpark-figures-research/1.0"}
            )
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return r.read()
        except (urllib.error.URLError, TimeoutError) as e:
            wait = 3 * (attempt + 1)
            print(f"  ! {type(e).__name__}: {e} — retry in {wait}s", flush=True)
            time.sleep(wait)
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--delay", type=float, default=DELAY_S,
                    help="seconds between snapshot fetches (raise if throttled)")
    args = ap.parse_args()

    OUT.mkdir(parents=True, exist_ok=True)

    # The CDX index throttles hard (503s). Cache it, and prefer the cache on a
    # retry -- the index is the fragile part, the snapshots themselves are fine.
    cache = OUT / "cdx.txt"
    print("querying the Wayback CDX index...")
    raw = get(CDX)
    if raw is None and cache.exists():
        print("  index unavailable; using the cached index")
        raw = cache.read_bytes()
    elif raw is not None:
        cache.write_bytes(raw)
    if raw is None:
        sys.exit("could not reach the CDX index and no cache at " + str(cache))

    wanted = {}
    for line in raw.decode("utf-8", "replace").splitlines():
        parts = line.split()
        if len(parts) < 3:
            continue
        ts, url = parts[0], parts[1]
        m = PAGE_RE.search(url)
        if not m:
            continue
        key = f"{m.group(1)}-{m.group(2)}"
        # keep the LATEST snapshot of each page
        if key not in wanted or ts > wanted[key][0]:
            wanted[key] = (ts, url)

    print(f"{len(wanted)} month pages to recover\n")
    manifest, got, skipped, failed = {}, 0, 0, []

    for i, (key, (ts, url)) in enumerate(sorted(wanted.items()), 1):
        dest = OUT / f"{key}.html"
        if dest.exists() and dest.stat().st_size > 0:
            skipped += 1
            manifest[key] = {"timestamp": ts, "original": url, "bytes": dest.stat().st_size}
            continue

        body = get(SNAPSHOT.format(ts=ts, url=urllib.parse.quote(url, safe=":/")))
        if body is None:
            failed.append(key)
            print(f"[{i:>3}/{len(wanted)}] {key}  FAILED")
        else:
            dest.write_bytes(body)
            got += 1
            manifest[key] = {"timestamp": ts, "original": url, "bytes": len(body)}
            print(f"[{i:>3}/{len(wanted)}] {key}  {len(body):>7} bytes  (snapshot {ts[:8]})",
                  flush=True)
            time.sleep(args.delay)

        if args.limit and got >= args.limit:
            print(f"stopping at --limit {args.limit}")
            break

    (OUT / "manifest.json").write_text(json.dumps(manifest, indent=2, sort_keys=True))
    print(f"\nrecovered {got}, already had {skipped}, failed {len(failed)}")
    if failed:
        print("  failed:", ", ".join(failed))
    print(f"-> {OUT}")


if __name__ == "__main__":
    sys.exit(main())
