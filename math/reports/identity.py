#!/usr/bin/env python3
"""Does each player's money ADD UP to the figure the recap states, and if not, why not?

    priced calls  -  vowel buys  ==  the figure the recap itself wrote

THE POINT OF THIS CHECK IS THAT IT NEEDS NO RULES. It does not know who opens a round, how
control rotates, what a Fortune Frenzy pays, or whether a prize folds. It only asks whether
the arithmetic closes -- so it is true whatever those rules turn out to be, which is what
separates it from every gate built on a rule somebody assumed.

WHEN IT CLOSES, NO CALLS ARE MISSING. That is the strong claim, and it is the one the
corpus most needs: a round can name a single player and still be provably complete, because
an omitted call would break the sum. Verified by hand on ep174022, whose three wheel rounds
close at $7,650, $6,200 and $7,150 and whose two single-player rounds are genuine
run-the-table rounds rather than truncated ones.

WHEN IT DOES NOT CLOSE, THERE ARE EXACTLY TWO CAUSES and the residual tells them apart:

  a RULE WE LACK      the player has a call nothing can price (a wedge whose value we have
                      never settled), so the residual is that call's payment and the
                      question is what the wedge pays, not what the agent missed.
  WHEEL-PAYMENT SHAPED  the residual is a real space for that season, or divides by a small
                      letter count into one. **This is NOT the same as a missing call, and
                      an earlier version of this report labelled it that way -- wrongly.**
                      Two were read by hand and BOTH were rules: ep486's $15,000 is a
                      half-car plate folding into the round figure ("another $15K Soul;
                      that was an $18,500 round for her"), and ep37918's -$2,000 is two
                      letters called on the Mystery Wedge, whose $1,000 face pays no cash,
                      so the recap's "risks $2,750" excludes them. A residual that looks
                      like a wheel payment usually IS one -- just one our pricing does not
                      know about yet. Read the round before calling it a missing call.

Anything else is reported UNEXPLAINED rather than forced into one of those, because a
residual that is not a wheel payment is usually a prize worth, a pooled fragment or a
defect, and guessing between them is how a wrong number gets called verified.

Nothing is written back. This reports; a derived value belongs in a reviewed pipeline step.

    python3 math/check.py identity
"""
import argparse
import collections
import json
import pathlib
import sys

BASE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE))
import validate_extraction as V            # noqa: E402  the SAME pricing G7 uses
try:
    import build_wheel_spaces as BWS       # noqa: E402  the SAME oracle G12 uses
except Exception:
    BWS = None

# How many letters a single omitted call might have carried. A run of more than five of one
# letter is vanishingly rare, and widening this only makes the "missing call" bucket
# absorb residuals it cannot really explain.
MAX_COUNT = 5


def spaces_for(season):
    if BWS is None or season is None:
        return frozenset()
    try:
        _label, sp = BWS.documented_for(season)
        return frozenset(sp or ())
    except Exception:
        return frozenset()


def classify(residual, spaces):
    """What KIND of thing could account for this residual, using arithmetic alone."""
    r = abs(residual)
    if r == 0:
        return "closes"
    if spaces:
        if r in spaces:
            return "wheel-payment shaped (flat)"
        for n in range(2, MAX_COUNT + 1):
            if r % n == 0 and (r // n) in spaces:
                return "wheel-payment shaped (/%d letters)" % n
    if r % 250 == 0 and r <= 1500:
        return "vowel-buy sized"
    return "UNEXPLAINED"


def load_tasks(run):
    """episode_id -> the task dict, so the validator's own walk can be reused verbatim."""
    out = {}
    for p in sorted((run / "tasks").glob("task_*.json")):
        try:
            d = json.loads(p.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            continue
        out[str(d.get("episode_id"))] = d
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", nargs="+", type=pathlib.Path, required=True)
    ap.add_argument("--show", type=int, default=12)
    args = ap.parse_args()

    tally = collections.Counter()
    shapes = collections.Counter()
    buckets = collections.defaultdict(list)
    wedges = collections.Counter()
    no_figure = 0

    for run in args.runs:
        tasks = load_tasks(run)
        for rp in sorted((run / "results").glob("*_task_*.json")):
            try:
                res = json.loads(rp.read_text(encoding="utf-8"))
            except json.JSONDecodeError:
                continue
            task = tasks.get(str(res.get("episode_id")))
            if task is None:
                continue
            season = V._num(task.get("season"))
            spaces = spaces_for(season)
            # THE VALIDATOR'S OWN WALK, so the fragment signal and the round pairing are
            # identical to the gate run rather than re-derived here.
            # Episode-level, so derived once: see validate_extraction's own call site.
            team_ep = V.rp.is_team_episode(task.get("rounds"))
            for rnd, er, carried in V.walk_rounds(task, res):
                # `walk_rounds` yields a task round with no extraction (not attempted) and
                # can yield an extraction with no task round (a label the slicer never
                # made). Neither is comparable, and only the first is expected.
                if er is None or rnd is None:
                    continue
                if not (er.get("stated_totals") or []):
                    no_figure += 1
                    continue
                notes, resid = [], []
                V._g7(rnd, er, notes, continues_fragment=bool(carried),
                      season=season, residuals=resid, team=team_ep)
                for r in resid:
                    where = "%s ep%s %s [%s %s]" % (
                        run.name, res.get("episode_id"), rnd.get("label"),
                        r["player"], r.get("kind") or "?")
                    v = r["verdict"]
                    if v == "closes":
                        tally["CLOSES -- no calls missing"] += 1
                        shapes[r.get("kind") or "?"] += 1
                        continue
                    if v.startswith("blocked"):
                        tally["RULE WE LACK -- an unpriceable wedge"] += 1
                        for w in r["blocked_wedges"]:
                            wedges[w] += 1
                        buckets["RULE WE LACK -- an unpriceable wedge"].append(
                            "%s  on %s" % (where, "+".join(r["blocked_wedges"]) or "?"))
                        continue
                    if v != "DOES NOT CLOSE":
                        tally[v] += 1
                        continue
                    gap = (r["stated"] or 0) - (r["priced"] or 0)
                    label = classify(gap, spaces)
                    tally[label] += 1
                    buckets[label].append(
                        "%s  residual $%s  (recap $%s, calls $%s)"
                        % (where, "{:,}".format(gap), "{:,}".format(r["stated"] or 0),
                           "{:,}".format(r["priced"] or 0)))

    total = sum(tally.values())
    print("=" * 78)
    print("THE IDENTITY:  priced calls - vowel buys  ==  the figure the recap states")
    print("=" * 78)
    print("  player-figures checked:                     %d" % total)
    print("  rounds stating no figure (out of scope):    %d\n" % no_figure)
    lead = ["CLOSES -- no calls missing", "house minimum explains it",
            "RULE WE LACK -- an unpriceable wedge"]
    order = lead + sorted(k for k in tally if k not in lead)
    for k in order:
        if tally[k]:
            print("  %-40s %5d  (%4.1f%%)" % (k, tally[k], 100.0 * tally[k] / max(total, 1)))
    if shapes:
        print("\n  of the figures that CLOSE, what the recap was stating:")
        for k, n in shapes.most_common():
            print("     %-12s %5d" % (k, n))
    if wedges:
        print("\n  wedges we cannot price, by figures they block:")
        for w, n in wedges.most_common(10):
            print("     %-22s %4d" % (w, n))
    for k in order:
        if k.startswith("CLOSES") or not buckets[k]:
            continue
        print("\n" + "-" * 78)
        print("%s  (%d)" % (k, tally[k]))
        for row in buckets[k][:args.show]:
            print("   " + row)
        if len(buckets[k]) > args.show:
            print("   ... and %d more" % (len(buckets[k]) - args.show))
    return 0


if __name__ == "__main__":
    sys.exit(main())
