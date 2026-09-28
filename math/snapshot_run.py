#!/usr/bin/env python3
"""Move an extraction run's INPUT and OUTPUT into committed storage, verified.

`math/data/local/` is gitignored on the grounds that it holds "resume checkpoints and
memo pickles -- regenerable". That is true of solver scratch and FLATLY FALSE of an LLM
extraction run: the full pass costs roughly 240M tokens and 40 hours, and the agents are
stochastic, so re-running would not reproduce it even if you paid twice. Left where it
lands, the most expensive artifact in the project sits on ONE machine, uncommitted and
unsynced.

So this copies the run into `math/data/shared/extraction/<run>/`, which IS committed:

    tasks.ndjson     the exact input each agent read, one episode per line
    results.ndjson   the agent output, one episode per line
    manifest.json    per-task sha256 plus the versions of every input

One NDJSON line per episode rather than ~12,800 small files: same content, smaller on
disk (32 MB against 49 MB for the tasks), one git entry instead of thousands, and
deltas that pack. Plain text, not gzipped -- git compresses better itself and can then
diff across versions.

**Why the manifest matters.** `answers.csv` changed three times in a single day. A
result is joined to its input by `episode_id`, so a later re-export would silently hand
a saved result different input than the agent actually read. Verifying each task
against the sha recorded at export time turns that from invisible into an error.

`calls.csv` is NOT a substitute for any of this. It drops every `note` -- 336 of them in
one 30-episode batch -- and those notes carry the board-INDEPENDENT corroboration the
spec requires for a corrected letter, plus the source-defect records. It also drops
`prose_answer`, `unclear` and `why`. Everything DERIVED (landed_on, the gates, the
verification stamps) can be recomputed from results.ndjson in seconds; nothing dropped
can be recovered without re-running.

Usage:
    python3 math/snapshot_run.py --run math/data/local/extraction/full
    python3 math/snapshot_run.py --run <dir> --name full --check-only
"""

import argparse
import hashlib
import json
import pathlib
import sys

BASE = pathlib.Path(__file__).resolve().parent
SHARED = BASE / "data" / "shared" / "extraction"


def sha(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", required=True, help="a local extraction run directory")
    ap.add_argument("--name", default=None, help="name under shared/extraction/")
    ap.add_argument("--check-only", action="store_true",
                    help="verify without writing anything")
    ap.add_argument("--pending", action="store_true",
                    help="RESUME: report the tasks that have no result yet, and write "
                         "nothing else. Implies --check-only.")
    ap.add_argument("--pending-shards", type=int, default=0, metavar="N",
                    help="RESUME: with --pending, also write pending_shard_1..N.txt "
                         "into tasks/, covering ONLY the episodes still missing a "
                         "result. Re-running the export instead would rewrite every "
                         "task file and drift their shas, stranding the results "
                         "already paid for.")
    args = ap.parse_args()

    run = pathlib.Path(args.run)
    tasks_dir, results_dir = run / "tasks", run / "results"
    if not tasks_dir.is_dir():
        sys.exit("no tasks/ under %s" % run)
    name = args.name or run.name
    out = SHARED / name

    man_path = tasks_dir / "manifest.json"
    manifest = json.loads(man_path.read_text()) if man_path.exists() else {}
    recorded = manifest.get("task_sha256") or {}
    if not recorded:
        print("WARNING: this export predates provenance stamping, so the tasks cannot "
              "be verified against what the agents read. Re-export to fix.")

    tasks, drift, missing_sha = {}, [], 0
    for p in sorted(tasks_dir.glob("task_*.json")):
        body = p.read_text()
        tasks[json.loads(body)["episode_id"]] = body
        want = recorded.get(p.name)
        if want is None:
            missing_sha += 1
        elif want != sha(body):
            drift.append(p.name)

    results, orphans, dupes = {}, [], 0
    for p in sorted(results_dir.glob("*.json")) if results_dir.is_dir() else []:
        if p.name.startswith("_"):
            continue
        try:
            d = json.loads(p.read_text())
        except json.JSONDecodeError as e:
            orphans.append("%s (invalid JSON: %s)" % (p.name, e))
            continue
        eid = d.get("episode_id")
        if eid not in tasks:
            orphans.append("%s (episode %s has no task)" % (p.name, eid))
            continue
        if eid in results:
            dupes += 1
            continue                      # a duplicated shard; keep the first
        results[eid] = d

    print("tasks     %5d" % len(tasks))
    print("results   %5d  (%.1f%% of tasks)"
          % (len(results), 100.0 * len(results) / max(len(tasks), 1)))
    if dupes:
        print("  duplicate results ignored: %d" % dupes)
    if missing_sha:
        print("  tasks with no recorded sha: %d" % missing_sha)
    if drift:
        print("\n*** %d TASK(S) CHANGED SINCE EXPORT ***" % len(drift))
        for n in drift[:10]:
            print("    %s" % n)
        print("A saved result would no longer describe the input its agent read.")
        print("Re-export and re-run those episodes, or restore the original tasks.")
    if orphans:
        print("\nresults with no matching task: %d" % len(orphans))
        for o in orphans[:10]:
            print("    %s" % o)

    if args.pending:
        pending = sorted(eid for eid in tasks if eid not in results)
        print("\nRESUME STATE")
        print("  done      %5d" % len(results))
        print("  pending   %5d" % len(pending))
        if drift:
            print("\nrefusing to write a resume list: %d task(s) have drifted, so the "
                  "completed results no longer describe their input." % len(drift))
            return 1
        if not pending:
            print("  nothing to resume -- every task has a result.")
            return 0
        n = args.pending_shards
        if n:
            per = (len(pending) + n - 1) // n
            wrote = 0
            for i in range(n):
                chunk = pending[i * per:(i + 1) * per]
                if not chunk:
                    continue
                (tasks_dir / ("pending_shard_%d.txt" % (i + 1))).write_text(
                    "\n".join("task_%d.json" % e for e in chunk))
                wrote += 1
            print("  wrote %d pending_shard_N.txt covering %d episode(s)"
                  % (wrote, len(pending)))
        else:
            for eid in pending[:20]:
                print("    task_%d.json" % eid)
            if len(pending) > 20:
                print("    ... and %d more" % (len(pending) - 20))
        return 0

    if args.check_only:
        return 1 if (drift or orphans) else 0
    if drift:
        sys.exit("refusing to snapshot a run whose input has drifted")

    out.mkdir(parents=True, exist_ok=True)
    with (out / "tasks.ndjson").open("w", encoding="utf-8") as fh:
        for eid in sorted(tasks):
            fh.write(json.dumps(json.loads(tasks[eid]), separators=(",", ":"),
                                ensure_ascii=False) + "\n")
    with (out / "results.ndjson").open("w", encoding="utf-8") as fh:
        for eid in sorted(results):
            fh.write(json.dumps(results[eid], separators=(",", ":"),
                                ensure_ascii=False) + "\n")
    (out / "manifest.json").write_text(json.dumps(manifest, indent=1))

    for f in ("tasks.ndjson", "results.ndjson"):
        print("  %-16s %6.1f MB" % (f, (out / f).stat().st_size / 1024 / 1024))
    print("\n-> %s" % out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
