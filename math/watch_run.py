#!/usr/bin/env python3
"""Watch an extraction run and SAY when it stalls, instead of leaving silence to be read as progress.

This exists because of a real failure on 2026-09-28: one of seven extraction agents died
after four of its five episodes, its completion notification never arrived because it never
completed, and the run was reported as "still running" for **two hours** on no evidence at
all. Nothing was watching, so nothing could say otherwise.

At the full run's scale that stops being an anecdote. With ~6,377 episodes at a handful per
agent, the run is well over a thousand agent invocations; an agent death is a certainty, not
a risk, and `snapshot_run --pending` is only the RECOVERY. This is the DETECTION.

The design point is that **silence must be impossible**. A watcher that prints only on
progress is indistinguishable from a watcher whose run has died, so this prints a line on
every completion AND a loud `STALLED` line when nothing has completed for `--stall-minutes`.
It exits non-zero on a stall, so a caller cannot mistake it for success either.

Emits one line per event, so it is usable directly as a `Monitor` command:

    python3 math/watch_run.py --run math/data/local/extraction/full --expect 6377

Run it in the foreground, or point a Monitor at it and let each line arrive as a
notification. On a stall, recover with:

    python3 math/snapshot_run.py --run <dir> --pending --pending-shards N
"""
import argparse
import pathlib
import sys
import time


def completed(results):
    """Episode ids with at least one result file, by the run's own naming convention."""
    out = set()
    if not results.is_dir():
        return out
    for p in results.glob("*_task_*.json"):
        stem = p.stem.rsplit("_task_", 1)
        if len(stem) == 2 and stem[1].isdigit():
            out.add(int(stem[1]))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", required=True)
    ap.add_argument("--expect", type=int, default=0,
                    help="episodes expected; default reads the task count")
    ap.add_argument("--stall-minutes", type=float, default=15.0,
                    help="no completion for this long is reported as a STALL")
    ap.add_argument("--poll-seconds", type=float, default=20.0)
    ap.add_argument("--max-hours", type=float, default=72.0)
    args = ap.parse_args()

    run = pathlib.Path(args.run)
    tasks, results = run / "tasks", run / "results"
    expect = args.expect or len(list(tasks.glob("task_*.json")))
    if not expect:
        sys.exit("nothing to watch: no --expect and no task files under %s" % tasks)

    seen = completed(results)
    print("WATCH  %s  %d/%d already done, stall threshold %.0f min"
          % (run.name, len(seen), expect, args.stall_minutes), flush=True)

    last_progress = time.time()
    deadline = time.time() + args.max_hours * 3600
    stall_s = args.stall_minutes * 60
    while time.time() < deadline:
        time.sleep(args.poll_seconds)
        now = completed(results)
        new = now - seen
        if new:
            for eid in sorted(new):
                print("DONE   episode %d   (%d/%d)" % (eid, len(now), expect), flush=True)
            seen = now
            last_progress = time.time()
        if len(seen) >= expect:
            print("COMPLETE  %d/%d" % (len(seen), expect), flush=True)
            return 0
        idle = time.time() - last_progress
        if idle > stall_s:
            # Loud, specific, and it names the recovery. A stall line that does not say
            # what to run is a line someone reads and then does nothing about.
            missing = sorted(
                int(p.stem.split("task_")[1]) for p in tasks.glob("task_*.json")
                if int(p.stem.split("task_")[1]) not in seen)
            print("STALLED  no completion for %.1f min; %d/%d done, %d outstanding"
                  % (idle / 60.0, len(seen), expect, len(missing)), flush=True)
            print("STALLED  outstanding: %s%s"
                  % (", ".join(str(m) for m in missing[:20]),
                     " ..." if len(missing) > 20 else ""), flush=True)
            print("STALLED  recover: python3 math/snapshot_run.py --run %s "
                  "--pending --pending-shards N" % run, flush=True)
            return 2
    print("TIMEOUT  gave up after %.1f h with %d/%d done"
          % (args.max_hours, len(seen), expect), flush=True)
    return 3


if __name__ == "__main__":
    sys.exit(main())
