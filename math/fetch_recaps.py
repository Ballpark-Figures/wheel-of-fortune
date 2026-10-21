#!/usr/bin/env python3
"""Pull the andynwof.wordpress.com post corpus via the public WordPress.com REST API.

Writes one JSON file per page of results into math/data/local/andynwof/pages/.
Resumable: re-running skips pages already on disk and continues from the recorded
cursor, so an interrupted run costs only the page it was mid-way through.

The corpus is regenerable from a public API, so it lives under math/data/local/
(gitignored). Anything derived and worth keeping goes to math/data/shared/.

Usage:
    python3 math/fetch_recaps.py              # full corpus
    python3 math/fetch_recaps.py --limit 3    # smoke test, 3 pages
    python3 math/fetch_recaps.py --new        # only posts newer than the corpus on disk

`--new` walks newest-first and stops at the first page holding a post already on disk. It
writes `page_0000_<stamp>_NN.json`, which sorts BEFORE the full-corpus pages, so a post
present in both is read from the newer copy (build_structure keeps the first it sees).
"""

import argparse
import json
import pathlib
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

SITE = "andynwof.wordpress.com"
API = f"https://public-api.wordpress.com/rest/v1.1/sites/{SITE}/posts/"
FIELDS = "ID,date,modified,title,slug,URL,categories,tags,content"
PER_PAGE = 100
DELAY_S = 0.5          # be a polite guest on someone else's server
RETRIES = 4

OUT = pathlib.Path(__file__).resolve().parent / "data" / "local" / "andynwof"
PAGES = OUT / "pages"
CURSOR = OUT / "cursor.json"


def fetch(params):
    url = API + "?" + urllib.parse.urlencode(params)
    last = None
    for attempt in range(RETRIES):
        try:
            req = urllib.request.Request(
                url, headers={"User-Agent": "ballpark-figures-research/1.0"}
            )
            with urllib.request.urlopen(req, timeout=60) as r:
                return json.load(r)
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as e:
            last = e
            backoff = 2 ** attempt
            print(f"  ! {type(e).__name__}: {e} — retrying in {backoff}s", flush=True)
            time.sleep(backoff)
    raise RuntimeError(f"giving up on {url}: {last}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=0, help="stop after N pages")
    ap.add_argument("--restart", action="store_true", help="ignore the saved cursor")
    ap.add_argument("--new", action="store_true",
                    help="fetch only posts newer than what is already on disk")
    args = ap.parse_args()
    if args.new:
        return fetch_new()

    PAGES.mkdir(parents=True, exist_ok=True)

    handle = None
    page_no = 0
    if CURSOR.exists() and not args.restart:
        saved = json.loads(CURSOR.read_text())
        handle, page_no = saved.get("handle"), saved.get("page", 0)
        if handle is None:
            print(f"cursor says the corpus is complete ({page_no} pages). "
                  f"Use --restart to refetch.")
            return
        print(f"resuming after page {page_no}")

    total_posts = 0
    started = time.time()
    while True:
        page_no += 1
        dest = PAGES / f"page_{page_no:04d}.json"

        params = {"number": PER_PAGE, "fields": FIELDS, "order_by": "date", "order": "DESC"}
        if handle:
            params["page_handle"] = handle

        data = fetch(params)
        posts = data.get("posts", [])
        if not posts:
            print("no posts returned — done.")
            handle = None
            break

        dest.write_text(json.dumps(data, ensure_ascii=False))
        total_posts += len(posts)
        found = data.get("found")
        print(f"page {page_no:>3}  {len(posts):>3} posts  "
              f"({total_posts} this run / {found} reported)  -> {dest.name}", flush=True)

        handle = data.get("meta", {}).get("next_page")
        CURSOR.write_text(json.dumps({"handle": handle, "page": page_no}))

        if handle is None:
            print("reached the end of the corpus.")
            break
        if args.limit and page_no >= args.limit:
            print(f"stopping at --limit {args.limit}; rerun to continue.")
            break
        time.sleep(DELAY_S)

    CURSOR.write_text(json.dumps({"handle": handle, "page": page_no}))
    print(f"\n{total_posts} posts in {time.time() - started:.0f}s "
          f"across {page_no} page(s) -> {PAGES}")


def fetch_new():
    have = set()
    for p in PAGES.glob("page_*.json"):
        have |= {x["ID"] for x in json.loads(p.read_text()).get("posts", [])}
    if not have:
        sys.exit("no corpus on disk -- run a full fetch first")
    stamp = time.strftime("%Y%m%d%H%M%S")
    handle, n, new = None, 0, 0
    while True:
        params = {"number": PER_PAGE, "fields": FIELDS, "order_by": "date", "order": "DESC"}
        if handle:
            params["page_handle"] = handle
        data = fetch(params)
        posts = data.get("posts", [])
        if not posts:
            break
        n += 1
        fresh = [x for x in posts if x["ID"] not in have]
        dest = PAGES / f"page_0000_{stamp}_{n:02d}.json"
        dest.write_text(json.dumps(data, ensure_ascii=False))
        new += len(fresh)
        print(f"page {n}: {len(posts)} posts, {len(fresh)} new -> {dest.name}", flush=True)
        handle = data.get("meta", {}).get("next_page")
        if len(fresh) < len(posts) or handle is None:
            break
        time.sleep(DELAY_S)
    print(f"{new} new posts")


if __name__ == "__main__":
    sys.exit(main())
