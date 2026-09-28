"""What does a WEDGE pay per letter? Derived by arithmetic, per season.

RULES.md carries a table of wedge cash values. An extraction agent's arithmetic
contradicted two of its rows on S43 episodes, and the table's own provenance is thin, so
this derives the values from every extracted round instead of from two episodes.

THE METHOD, which is the only sound one available: take a round whose stated total the
recap itself prints, price every call that CAN be priced (`validate_extraction._call_money`,
the same logic G7 uses), and require that exactly ONE call is an unpriced wedge landing.
Then that wedge's per-letter payment is forced:

    per_letter = (stated_total - priced_sum) / that call's letter count

Rounds with two unknowns are DROPPED -- with more than one unpriced wedge the arithmetic
cannot attribute the gap, and guessing which one took it is inventing a number.

This is a DERIVED quantity and it inherits every assumption in the round: if the stated
total is a recapper typo, or a vowel rule is wrong, the error lands here. So the output
is a distribution per (wedge, season), not a single value, and a wedge whose values
scatter is telling you the derivation failed rather than that the wheel changed.
"""
import argparse
import collections
import glob
import json
import re
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import validate_extraction as V  # noqa: E402

BANKS_NOTHING = {"lost", "at_risk"}


def wedge_of(c):
    """Canonical wedge bucket -- DELEGATES to validate_extraction.normalize_wedge.

    This bucketing used to live here, and the pricing table in validate_extraction keyed on
    the LITERAL wedge string instead, so the two disagreed: 4,368 of 5,382 gift-tag mentions
    are sponsor-named (`Maui Jim gift tag`), which this function bucketed correctly and the
    pricing table could never match. One normaliser now, so a derivation and a join always
    mean the same thing by a wedge name.
    """
    key = V.normalize_wedge(c.get("wedge"))
    if key is None:
        return None if not (c.get("wedge") or "").strip() else "PRIZE/OTHER"
    return key


def _flat_or_per(by_n):
    """FLAT or PER LETTER, scored by how many observations each best value explains.

    Deliberately NOT all-or-nothing. Every gap here is a DERIVED residual and inherits
    every assumption in its round, so one contaminated round would veto a rule that
    twenty clean ones support. Each hypothesis is therefore fitted at its own best
    value -- the flat amount, or the per-letter rate -- and scored by the count it
    explains exactly; the verdict goes to whichever explains strictly more, and only
    when the wedge was seen at two or more letter counts.
    """
    obs = [(n, g) for n in by_n for g in by_n[n]]
    if len({n for n, _ in obs}) < 2:
        return "cannot discriminate -- only one letter count observed"
    flat_v, flat_hits = collections.Counter(g for _, g in obs).most_common(1)[0]
    per = collections.Counter(g // n for n, g in obs if g % n == 0)
    per_v, per_hits = per.most_common(1)[0] if per else (None, 0)
    tot = len(obs)
    if flat_hits == per_hits:
        return ("both fit equally -- flat $%s and $%s/letter each explain %d of %d"
                % (flat_v, per_v, flat_hits, tot))
    if flat_hits > per_hits:
        return ("FLAT $%d -- explains %d of %d; best per-letter ($%s) explains %d"
                % (flat_v, flat_hits, tot, per_v, per_hits))
    return ("PER LETTER $%d -- explains %d of %d; best flat ($%d) explains %d"
            % (per_v, per_hits, tot, flat_v, flat_hits))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", nargs="+", required=True)
    ap.add_argument("--raw", action="store_true",
                    help="also print the RAW (count, gap) pairs and a flat-vs-per-letter "
                         "verdict. The default output divides the gap by the letter count, "
                         "which ASSUMES per-letter and so cannot test it.")
    args = ap.parse_args()

    derived = collections.defaultdict(list)     # wedge -> [(season, per_letter)]
    raw = collections.defaultdict(list)         # wedge -> [(season, count, gap)]
    dropped = collections.Counter()
    for run in args.runs:
        run = pathlib.Path(run)
        tasks = {}
        for f in glob.glob(str(run / "tasks" / "task_*.json")):
            t = json.loads(pathlib.Path(f).read_text(encoding="utf-8"))
            tasks[t["episode_id"]] = t
        for f in sorted(glob.glob(str(run / "results" / "*_task_*.json"))):
            r = json.loads(pathlib.Path(f).read_text(encoding="utf-8"))
            t = tasks.get(r.get("episode_id"))
            if not t:
                continue
            season = t.get("season")
            for rnd, er, _carried in V.walk_rounds(t, r):
                if not rnd:
                    continue
                # A stated total that FOLDS IN a prize's worth is not cash, and from
                # S22 on the recapper folds it uniformly (measured in RULES.md). Such a
                # round would hand the whole trip value to the wedge: $4,310 and $7,202
                # both appeared that way before this guard. If the prose states a prize
                # worth at all, the total cannot be trusted as cash.
                if re.search(r"worth \$", rnd.get("prose") or ""):
                    dropped["a prize worth is stated -- the total may fold it in"] += 1
                    continue
                totals = [x for x in (er.get("stated_totals") or [])
                          if x.get("kind") in ("solve", "lost", "round")
                          and V._num(x.get("amount")) is not None]
                if len(totals) != 1:
                    dropped["no single stated total"] += 1
                    continue
                stated = V._num(totals[0]["amount"])
                who = V.first_name(totals[0].get("player") or "")
                calls = [c for c in (er.get("calls") or [])
                         if V.first_name(c.get("player") or "") == who]
                if not calls:
                    dropped["stated total names nobody who called"] += 1
                    continue
                rate = V._num(er.get("speed_up_rate"))
                priced, unknown = 0, []
                for c in calls:
                    amt, ok = V._call_money(c, rate)
                    if not ok:
                        unknown.append(c)
                    else:
                        priced += amt
                if len(unknown) != 1:
                    dropped["%d unknowns -- cannot attribute the gap" % len(unknown)] += 1
                    continue
                c = unknown[0]
                w = wedge_of(c)
                if not w:
                    dropped["the unknown call carries no wedge"] += 1
                    continue
                n = V._num(c.get("count")) or 1
                gap = stated - priced
                # Recorded BEFORE the divisibility drop below, deliberately. A gap that
                # does NOT divide by the letter count is evidence the wedge pays FLAT,
                # so discarding it here would throw away the only rounds that can refute
                # per-letter -- which is how a per-letter reading gets confirmed by a
                # filter that admits nothing else.
                raw[w].append((season, int(n), int(gap)))
                if gap % n:
                    dropped["gap does not divide by the letter count"] += 1
                    continue
                derived[w].append((season, gap // n))

    print("DERIVED per-letter payment, by wedge and season\n")
    for w in sorted(derived, key=lambda k: -len(derived[k])):
        vals = derived[w]
        per_season = collections.defaultdict(list)
        for s, v in vals:
            per_season[s].append(v)
        allv = collections.Counter(v for _, v in vals)
        print("%s  (n=%d)" % (w, len(vals)))
        print("   values seen: %s" % ", ".join(
            "$%d x%d" % (v, c) for v, c in sorted(allv.items())))
        for s in sorted(per_season, key=lambda x: int(x) if str(x).isdigit() else 0):
            print("     S%-3s %s" % (s, sorted(per_season[s])))
        print()
    if args.raw:
        print("=" * 74)
        print("RAW (count, gap) pairs -- FLAT vs PER-LETTER\n")
        print("A wedge paying a FLAT amount shows the SAME gap at every letter count.")
        print("A wedge paying PER LETTER shows a gap PROPORTIONAL to the count.")
        print("Only a wedge observed at TWO OR MORE counts can tell the two apart, and")
        print("a single count is exactly the evidence the existing table was built on.\n")
        for w in sorted(raw, key=lambda k: -len(raw[k])):
            by_n = collections.defaultdict(list)
            for _s, n_, g_ in raw[w]:
                by_n[n_].append(g_)
            counts = sorted(by_n)
            print("%s  (n=%d, observed at counts %s)" % (
                w, len(raw[w]), ", ".join(str(c) for c in counts)))
            for n_ in counts:
                gaps = collections.Counter(by_n[n_])
                print("     count=%-2d  gaps: %s" % (
                    n_, ", ".join("$%d x%d" % (g, c) for g, c in sorted(gaps.items()))))
            print("     VERDICT: %s" % _flat_or_per(by_n))
            print()
        print("=" * 74)
    print("rounds dropped (each would have needed a guess):")
    for k, c in dropped.most_common():
        print("  %-46s %5d" % (k, c))
    return 0


if __name__ == "__main__":
    sys.exit(main())
