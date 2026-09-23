#!/usr/bin/env python3
"""Commit a snapshot of the RAW corpus, so the input to everything stays reproducible.

`fetch_recaps.py` pulls the blog in 193 seconds, which makes the corpus look
regenerable -- and it is, until a post is EDITED. Andy revises recaps; a re-fetch a
year from now may not return what an extraction agent actually read, and nothing
downstream would notice. 17 MB in git removes that whole class of doubt.

Writes math/data/shared/corpus/andynwof_posts.ndjson (one post per line, id-sorted)
plus a manifest with the post count and a sha over the content, so a later fetch can
be diffed against it rather than trusted.

Usage:
    python3 math/snapshot_corpus.py
"""

import datetime
import hashlib
import json
import pathlib
import sys

BASE = pathlib.Path(__file__).resolve().parent
PAGES = BASE / "data" / "local" / "andynwof" / "pages"
OUT = BASE / "data" / "shared" / "corpus"

# The fields an extraction actually depends on. The API returns a great deal more --
# author avatars, per-post metadata, rendered excerpts -- which would triple the size
# without making anything more reproducible.
KEEP = ("ID", "date", "modified", "title", "URL", "content")


def main():
    if not PAGES.is_dir():
        sys.exit("missing %s - run fetch_recaps.py first" % PAGES)
    posts = {}
    for p in sorted(PAGES.glob("page_*.json")):
        for post in json.loads(p.read_text()).get("posts", []):
            posts[post["ID"]] = {k: post.get(k) for k in KEEP}
    if not posts:
        sys.exit("no posts found under %s" % PAGES)

    OUT.mkdir(parents=True, exist_ok=True)
    body = "".join(
        json.dumps(posts[i], separators=(",", ":"), ensure_ascii=False) + "\n"
        for i in sorted(posts))
    (OUT / "andynwof_posts.ndjson").write_text(body, encoding="utf-8")
    (OUT / "manifest.json").write_text(json.dumps({
        "posts": len(posts),
        "fields": list(KEEP),
        "sha256": hashlib.sha256(body.encode("utf-8")).hexdigest(),
        "snapshot_utc": datetime.datetime.now(datetime.timezone.utc)
                                 .isoformat(timespec="seconds"),
        "source": "public-api.wordpress.com/rest/v1.1/sites/andynwof.wordpress.com",
    }, indent=1))
    print("%d posts -> %.1f MB" % (len(posts), len(body.encode("utf-8")) / 1024 / 1024))
    print("-> %s" % OUT)


if __name__ == "__main__":
    main()
