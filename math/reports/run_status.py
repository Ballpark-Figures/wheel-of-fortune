#!/usr/bin/env python3
"""Which dispatched shards are DONE, according to the results on disk?

Reads every `tasks/dispatch_<prefix>.json` (written by `export_for_extraction.py
--dispatch`) and counts, per shard, how many of its episodes have a `<shard>_task_<EP>.json`
in `results/`, with the time of the last one written.

This is the record of progress. Completion notices are not: on 2026-10-07 a shard that had
saved all 10 episodes was reported as still running for ~50 minutes because the agent's
tally of notices slipped. Run this before saying anything is still running.

    python3 math/check.py run-status
"""
import datetime
import json
import pathlib
import re

BASE = pathlib.Path(__file__).resolve().parent.parent
RUN = BASE / "data" / "local" / "extraction" / "census1"


def main():
    tasks, results = RUN / "tasks", RUN / "results"
    manifests = sorted(tasks.glob("dispatch_*.json"))
    if not manifests:
        print("no dispatch_*.json under %s -- nothing was dispatched with --dispatch" % tasks)
        return
    done_files = {p.name: p.stat().st_mtime for p in results.glob("*_task_*.json")}
    for m in manifests:
        shards = json.loads(m.read_text())
        full = partial = empty = 0
        lines = []
        for name, eps in shards.items():
            got = [done_files.get("%s_%s" % (name, f)) for f in eps]
            n = sum(1 for g in got if g)
            last = max((g for g in got if g), default=None)
            when = datetime.datetime.fromtimestamp(last).strftime("%H:%M") if last else "-"
            if n == len(eps):
                full += 1
            elif n:
                partial += 1
                lines.append("  %s  %d/%d episodes saved, last at %s" % (name, n, len(eps), when))
            else:
                empty += 1
                lines.append("  %s  0/%d episodes saved" % (name, len(eps)))
        print("%s: %d shard(s) -- %d complete, %d partial, %d with nothing saved"
              % (m.stem.replace("dispatch_", ""), len(shards), full, partial, empty))
        for l in lines:
            print(l)


if __name__ == "__main__":
    main()
