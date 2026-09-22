#!/usr/bin/env python3
"""Export recaps as self-contained extraction tasks for the LLM pass (Phase 3).

One task = one episode. The episode is the right unit because the penalty box, our
independent miss ledger, is per-episode; splitting finer would throw that check away.

Each task carries everything needed to extract AND to check the extraction:
round labels, types, categories, the board states, the already-recovered answer, and
the prose. The answers are included deliberately -- the extractor should not be
re-deriving what we already know deterministically, it should be reading CALLS.

Usage:
    python3 math/export_for_extraction.py --n 40 --out <dir>
    python3 math/export_for_extraction.py --n 40 --out <dir> --require-penalty-box
"""

import argparse
import csv
import json
import pathlib
import random
import sys

BASE = pathlib.Path(__file__).resolve().parent
SRC = BASE / "data" / "local" / "andynwof" / "structure.ndjson"
ANSWERS = BASE / "data" / "shared" / "answers.csv"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=40)
    ap.add_argument("--out", required=True)
    ap.add_argument("--require-penalty-box", action="store_true",
                    help="only episodes with the independent miss ledger")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--shard", type=int, default=0, help="split output into N shards")
    args = ap.parse_args()

    answers = {}
    for r in csv.DictReader(ANSWERS.open(encoding="utf-8")):
        if not r["flag"]:
            answers[(r["url"], r["round_label"])] = r["answer"]

    pool = []
    for line in SRC.open(encoding="utf-8"):
        d = json.loads(line)
        if args.require_penalty_box and not d["penalty_box"]:
            continue
        if not any(r["type"] == "wheel" for r in d["rounds"]):
            continue
        pool.append(d)

    random.seed(args.seed)
    random.shuffle(pool)
    picked = pool[: args.n]

    out = pathlib.Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    written = []
    for d in picked:
        task = {
            "episode_id": d["id"],
            "air_date": d.get("air_date"),
            "season": d["season"],
            "url": d["url"],
            "rounds": [
                {
                    "label": r["label"],
                    "type": r["type"],
                    "category": r["category"],
                    "known_answer": answers.get((d["url"], r["label"])),
                    "board_states": r["boards"],
                    "prose": r["body"],
                }
                for r in d["rounds"]
            ],
        }
        p = out / f"task_{d['id']}.json"
        p.write_text(json.dumps(task, indent=2, ensure_ascii=False))
        written.append(p.name)

    if args.shard:
        per = (len(written) + args.shard - 1) // args.shard
        for i in range(args.shard):
            chunk = written[i * per:(i + 1) * per]
            if chunk:
                (out / f"shard_{i+1}.txt").write_text("\n".join(chunk))
    (out / "manifest.json").write_text(json.dumps(
        {"count": len(written), "files": written,
         "require_penalty_box": args.require_penalty_box}, indent=2))
    print(f"wrote {len(written)} tasks -> {out}")
    if args.shard:
        print(f"sharded into {args.shard} lists (shard_N.txt)")


if __name__ == "__main__":
    sys.exit(main())
