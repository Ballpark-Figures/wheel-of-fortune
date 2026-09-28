"""The RESUME path: a killed run continues without re-extracting what it already paid for.

The full extraction pass is roughly 240M tokens over 28-50 hours. Without a resume,
one power cut, one crashed shard or one closed laptop is a total loss -- and the
obvious recovery, re-running the export, is the WORST available move: it rewrites every
task file, so their shas drift, and `snapshot_run` then refuses the run outright because
the saved results no longer describe the input their agents read. Every completed
episode is stranded.

So resume works by RE-SHARDING the tasks already on disk, never regenerating them.
These tests pin that: the pending set is exactly the episodes with no result, the shard
lists cover exactly those, no task file is touched, and a drifted run refuses to emit a
resume list at all rather than handing back a list that would produce unjoinable output.

Fixtures are synthetic -- no real run is read, so the tests cannot be broken by someone
re-rendering a trial.
"""
import hashlib
import json
import pathlib
import shutil
import subprocess
import sys
import tempfile

BASE = pathlib.Path(__file__).resolve().parent
FAILED = []


def check(label, got, want):
    if got != want:
        FAILED.append("%s\n     got:  %r\n     want: %r" % (label, got, want))
    else:
        print("  ok  %s" % label)


def build_run(tmp, n_tasks, done_ids, drift_ids=()):
    """A minimal run directory: n tasks, results for `done_ids`, manifest with shas."""
    run = pathlib.Path(tmp)
    tasks, results = run / "tasks", run / "results"
    tasks.mkdir(parents=True)
    results.mkdir(parents=True)
    shas = {}
    for i in range(n_tasks):
        eid = 1000 + i
        body = json.dumps({"episode_id": eid, "season": 40, "rounds": []}, indent=2)
        (tasks / ("task_%d.json" % eid)).write_text(body)
        # A DRIFTED task is one whose recorded sha no longer matches the file, which is
        # what a re-export produces. Recorded deliberately from different bytes.
        stamp = body + " " if eid in drift_ids else body
        shas["task_%d.json" % eid] = hashlib.sha256(stamp.encode("utf-8")).hexdigest()
    (tasks / "manifest.json").write_text(json.dumps({"task_sha256": shas}))
    for eid in done_ids:
        (results / ("alpha_task_%d.json" % eid)).write_text(
            json.dumps({"episode_id": eid, "rounds": []}))
    return run


def run_pending(run, shards=0):
    cmd = [sys.executable, str(BASE / "snapshot_run.py"), "--run", str(run), "--pending"]
    if shards:
        cmd += ["--pending-shards", str(shards)]
    p = subprocess.run(cmd, capture_output=True, text=True)
    return p.returncode, p.stdout


def test_pending_is_exactly_the_unextracted():
    tmp = tempfile.mkdtemp()
    try:
        run = build_run(tmp, 10, done_ids=[1000, 1001, 1002, 1005, 1009])
        rc, out = run_pending(run)
        check("exits clean", rc, 0)
        check("done count", "done          5" in out, True)
        check("pending count", "pending       5" in out, True)
        named = sorted(l.strip() for l in out.splitlines()
                       if l.strip().startswith("task_"))
        check("names exactly the unextracted", named,
              ["task_1003.json", "task_1004.json", "task_1006.json",
               "task_1007.json", "task_1008.json"])
    finally:
        shutil.rmtree(tmp)


def test_shards_cover_pending_only_and_touch_no_task():
    tmp = tempfile.mkdtemp()
    try:
        run = build_run(tmp, 10, done_ids=[1000, 1001, 1002, 1005, 1009])
        before = {p.name: p.read_text() for p in (run / "tasks").glob("task_*.json")}
        rc, out = run_pending(run, shards=3)
        check("exits clean", rc, 0)
        listed = []
        for p in sorted((run / "tasks").glob("pending_shard_*.txt")):
            listed += p.read_text().split("\n")
        check("shards cover exactly the pending set", sorted(listed),
              ["task_1003.json", "task_1004.json", "task_1006.json",
               "task_1007.json", "task_1008.json"])
        check("no episode appears in two shards", len(listed), len(set(listed)))
        after = {p.name: p.read_text() for p in (run / "tasks").glob("task_*.json")}
        check("no task file was rewritten", after, before)
    finally:
        shutil.rmtree(tmp)


def test_nothing_pending_is_not_an_error():
    tmp = tempfile.mkdtemp()
    try:
        run = build_run(tmp, 3, done_ids=[1000, 1001, 1002])
        rc, out = run_pending(run)
        check("exits clean", rc, 0)
        check("says so", "nothing to resume" in out, True)
    finally:
        shutil.rmtree(tmp)


def test_drift_refuses_to_emit_a_resume_list():
    """The case a re-export creates, and the one that must never quietly succeed."""
    tmp = tempfile.mkdtemp()
    try:
        run = build_run(tmp, 6, done_ids=[1000, 1001], drift_ids={1000, 1003})
        rc, out = run_pending(run, shards=2)
        check("exits non-zero", rc, 1)
        check("says it is refusing", "refusing to write a resume list" in out, True)
        check("wrote no shard list",
              list((run / "tasks").glob("pending_shard_*.txt")), [])
    finally:
        shutil.rmtree(tmp)


if __name__ == "__main__":
    for fn in (test_pending_is_exactly_the_unextracted,
               test_shards_cover_pending_only_and_touch_no_task,
               test_nothing_pending_is_not_an_error,
               test_drift_refuses_to_emit_a_resume_list):
        print("\n%s" % fn.__name__)
        fn()
    print()
    if FAILED:
        for f in FAILED:
            print("FAIL %s" % f)
        sys.exit(1)
    print("all resume tests pass")
