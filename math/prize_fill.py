#!/usr/bin/env python3
"""Fill a missing PRIZE WORTH on rounds that fail G7 only for want of it -- plan, then merge.

WHY. G7 accepts a round figure that carries a prize's worth only when the reader recorded
that worth in `prizes[].figure` (see `_g7`, "A FIGURE MAY CARRY THE PLAYER'S PRIZE WORTH").
Batches before n7 were read before the brief asked for it, and in 174 failing census1
figures the prize is recorded with no worth. ~78% of those recaps never print one, so only
rounds whose own text shows a worth are worth asking about.

TWO STEPS, and the reader sits between them:

  --plan RUN     freeze the target list (`tasks/prizefill.json`) and shard files
                 (`tasks/prizefill_NN.txt`). A target is a player figure that FAILS G7, whose
                 player has a prize with no figure, whose gap is POSITIVE (a folded worth can
                 only add) and whose round text names a worth or the gap amount.
  --merge RUN    read the readers' `results/prizefill_NN.ndjson` and fill `figure` on the
                 matching prize -- ONLY where it is null, never replacing anything -- after
                 CHECKING each answer: its `quote` must appear verbatim in the episode text and
                 contain the figure. A fill that fails the check is reported, not applied.
                 Every applied fill is marked `figure_source: "prize_fill"`.

The reader supplies the number; this file only checks that the page prints it.
"""
import argparse
import collections
import json
import pathlib
import re
import sys

BASE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(BASE))
import validate_extraction as V  # noqa: E402


def _results(run):
    for res in sorted((run / "results").glob("*_task_*.json")):
        ep = re.search(r"_task_(\d+)\.json", res.name).group(1)
        yield ep, res


def plan(run, per):
    targets = []
    for ep, res in _results(run):
        try:
            task = json.load(open(run / "tasks" / f"task_{ep}.json"))
            result = json.load(open(res))
        except (OSError, ValueError):
            continue
        season = V._num(task.get("season"))
        for rnd, er, carried in V.walk_rounds(task, result):
            rs = []
            V._g7(rnd, er, [], continues_fragment=bool(carried), season=season, residuals=rs)
            prizes = [p for p in er.get("prizes") or [] if isinstance(p, dict)]
            for x in rs:
                if (x["verdict"] != "DOES NOT CLOSE" or x["priced"] is None
                        or not isinstance(x["stated"], (int, float))):
                    continue
                mine = [p for p in prizes if str(p.get("player") or "") == x["player"]]
                if not mine or any(V._num(p.get("figure")) for p in mine):
                    continue
                gap = int(x["stated"] - x["priced"])
                if gap <= 0:
                    continue
                body = rnd.get("prose") or ""
                forms = {"{:,}".format(gap)}
                if gap % 1000 == 0:
                    forms |= {"%dK" % (gap // 1000), "%dk" % (gap // 1000)}
                if not (any(f in body for f in forms) or re.search(r"worth", body, re.I)):
                    continue
                targets.append({"episode": ep, "result_file": res.name,
                                "round": er.get("label"), "player": x["player"],
                                "prizes": [p.get("name") for p in mine]})
    if not targets:
        sys.exit("no targets -- the probe is broken, not the data")
    eps = sorted({t["episode"] for t in targets})
    (run / "tasks" / "prizefill.json").write_text(json.dumps(targets, indent=1))
    for i in range(0, len(eps), per):
        (run / "tasks" / ("prizefill_%02d.txt" % (i // per + 1))).write_text(
            "\n".join(eps[i:i + per]) + "\n")
    print("prize fill: %d target figure(s) in %d episode(s), %d shard(s) of up to %d"
          % (len(targets), len(eps), (len(eps) + per - 1) // per, per))


def merge(run):
    targets = json.load(open(run / "tasks" / "prizefill.json"))
    want = {(t["episode"], t["round"], t["player"]): t for t in targets}
    c = collections.Counter()
    edits = collections.defaultdict(list)
    for nd in sorted((run / "results").glob("prizefill_*.ndjson")):
        for line in nd.read_text().splitlines():
            if not line.strip():
                continue
            a = json.loads(line)
            key = (str(a.get("episode")), a.get("round"), a.get("player"))
            fig = V._num(a.get("figure"))
            if key not in want:
                c["answer for a round not on the list -- ignored"] += 1
                continue
            if fig is None:
                c["reader found no printed worth"] += 1
                continue
            text = json.load(open(run / "tasks" / f"task_{key[0]}.json")).get("episode_text") or ""
            q = (a.get("quote") or "").strip()
            forms = {"{:,}".format(int(fig)), str(int(fig))}
            if fig % 1000 == 0:
                forms |= {"%dK" % (fig // 1000), "%dk" % (fig // 1000)}
            if not q or q not in text or not any(f in q for f in forms):
                c["REFUSED: quote not on the page or does not carry the figure"] += 1
                print("  refused %s %s %s: %r" % (key + (q[:80],)))
                continue
            edits[want[key]["result_file"]].append((key, a, fig))
    for fname, items in edits.items():
        path = run / "results" / fname
        r = json.load(open(path))
        for key, a, fig in items:
            done = False
            for rd in r.get("rounds", []):
                if rd.get("label") != key[1]:
                    continue
                cands = [p for p in rd.get("prizes") or [] if isinstance(p, dict)
                         and str(p.get("player") or "") == key[2] and p.get("figure") in (None, "")]
                named = [p for p in cands if a.get("prize") and p.get("name") == a.get("prize")]
                for p in (named or cands)[:1]:
                    p["figure"] = fig
                    p["figure_source"] = "prize_fill"
                    p["figure_quote"] = a.get("quote")
                    done = True
            c["applied" if done else "no null prize slot to fill -- skipped"] += 1
        path.write_text(json.dumps(r, indent=1, ensure_ascii=False))
    for k, v in c.most_common():
        print("  %4d  %s" % (v, k))


def main():
    ap = argparse.ArgumentParser()
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--plan")
    g.add_argument("--merge")
    ap.add_argument("--per", type=int, default=10)
    a = ap.parse_args()
    if a.plan:
        plan(pathlib.Path(a.plan), a.per)
    else:
        merge(pathlib.Path(a.merge))


if __name__ == "__main__":
    main()
