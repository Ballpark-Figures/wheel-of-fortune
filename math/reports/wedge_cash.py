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

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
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


# The three shapes a wedge's cash value can take in this game. The third one is not an
# embellishment: it is the PLATE-ON-A-SPACE grammar RULES.md already documents for the
# 1/2-car plate and the named `$10K` -- a fixed worth, PLUS the space it is sitting on, times
# the letter count.
#
# IT WAS MISSING HERE, AND ITS ABSENCE PRODUCED A WRONG VERDICT ON THE GIFT TAG for days.
# With only flat and per-letter in the model space this function reported "PER LETTER $1000,
# explains 17 of 51" -- and the omitted third shape explains 33 of the same 51, with eleven
# observations at EACH of counts 1, 2 and 3. Worse, the caller DROPS any gap that does not
# divide evenly by the letter count, which is exactly what this shape produces ($2,500 over
# three letters is $833.33 a letter), so the discriminating evidence was being discarded as
# contamination before it could be scored. A model space that cannot express the right answer
# returns a confident wrong one, and nothing about the output said so.
#
# This is the bound-is-part-of-the-objective failure in miniature: the question was never
# "flat or per-letter", it was "what does this wedge pay", and only the first was ever asked.
def _shape_verdict(by_n):
    """FLAT, PER LETTER, or WORTH + count x SPACE -- scored by observations explained.

    Deliberately NOT all-or-nothing. Every gap here is a DERIVED residual and inherits
    every assumption in its round, so one contaminated round would veto a rule that
    twenty clean ones support. Each hypothesis is fitted at its own best parameters and
    scored by the count it explains EXACTLY; the verdict goes to whichever explains
    strictly more, and only when the wedge was seen at two or more letter counts.
    """
    obs = [(n, g) for n in by_n for g in by_n[n]]
    if len({n for n, _ in obs}) < 2:
        return "cannot discriminate -- only one letter count observed"
    tot = len(obs)
    flat_v, flat_hits = collections.Counter(g for _, g in obs).most_common(1)[0]
    per = collections.Counter(g // n for n, g in obs if g % n == 0)
    per_v, per_hits = per.most_common(1)[0] if per else (None, 0)
    # WORTH + count x SPACE. Both parameters are swept over the wheel's real cash spaces
    # rather than fitted freely, so the winner has to be a value the wheel actually carries
    # -- the same admissibility test the rest of this pipeline uses. A free fit over two
    # parameters would explain almost anything.
    SPACES = (300, 400, 500, 550, 600, 650, 700, 800, 850, 900, 1000)
    WORTHS = (500, 1000, 2000, 2500, 5000, 10000)
    best = (0, None, None)
    for w in WORTHS:
        for sp in SPACES:
            hits = sum(1 for n, g in obs if g == w + sp * n)
            if hits > best[0]:
                best = (hits, w, sp)
    plate_hits, plate_w, plate_sp = best
    ranked = sorted((
        (flat_hits, "FLAT $%s" % flat_v),
        (per_hits, "PER LETTER $%s" % per_v),
        (plate_hits, "WORTH $%s + count x $%s" % (plate_w, plate_sp)),
    ), reverse=True)
    (h1, n1), (h2, n2), (h3, n3) = ranked
    if h1 == h2:
        return ("AMBIGUOUS -- %s and %s each explain %d of %d" % (n1, n2, h1, tot))
    return ("%s -- explains %d of %d; then %s (%d), %s (%d)"
            % (n1, h1, tot, n2, h2, n3, h3))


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
    adjusted = collections.Counter()            # wedge -> derivations needing a worth subtraction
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
                # A stated total FOLDS IN a prize's worth, so it is not cash. The first
                # version of this guard DROPPED every such round -- 860 of them, the
                # second-largest discard -- which threw away exactly the rounds that are
                # solvable: if the recap PRINTS the worth, it can be subtracted, and the
                # residual is the wedge's cash. Dropping them made the prize/trip row
                # underivable using the very rounds that would settle it.
                #
                # Subtraction is only sound when the prose names ONE worth. With two
                # prizes in a round there is no way to tell which is inside the figure,
                # so those still drop. And these derivations are TAGGED rather than
                # merged, because they rest on the folding convention while the others do
                # not -- two populations, and mixing them would hide a wrong assumption
                # inside a bigger n.
                worths = re.findall(r"worth \$([\d,]+)", rnd.get("prose") or "")
                worth_adj = 0
                if len(worths) > 1:
                    dropped["several prize worths stated -- cannot attribute"] += 1
                    continue
                if len(worths) == 1:
                    worth_adj = int(worths[0].replace(",", ""))
                elif re.search(r"worth \$", rnd.get("prose") or ""):
                    # A worth is mentioned but not in a parseable form.
                    dropped["a prize worth is stated but unparseable"] += 1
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
                # THE UNIQUENESS PRINCIPLE, applied to the folding question.
                #
                # A first attempt simply subtracted the stated worth, assuming the recapper
                # folds it in. That produced NEGATIVE payments -- down to -$9,150 -- in 13
                # of the 14 rounds it touched, which is impossible and proves the folding
                # assumption false for most of them: either the figure is cash-only, or the
                # worth belongs to a different player than the total does.
                #
                # So neither reading is assumed. Both are computed, and a derivation is
                # accepted ONLY when exactly one of them is admissible. Two admissible
                # readings mean the round cannot decide between them, which is a drop.
                #
                # NOTE WHAT THIS RESOLVES TO IN PRACTICE, because the asymmetry is not
                # obvious: folded = cash-only - worth, so folded is ALWAYS the smaller of
                # the two. Whenever folded is admissible, cash-only is admissible as well,
                # and the round drops as ambiguous. **The folded reading therefore can
                # never be uniquely selected**, and every derivation this produces uses
                # the cash-only figure.
                #
                # That is not a bug, it is the measurement: of the 32 rounds the lifted
                # guard admits, 28 give a NEGATIVE folded value, which proves the stated
                # figure does not contain that worth at all. Only 4 are ambiguous. The
                # likeliest reason is that the worth named in a round's prose frequently
                # belongs to a different player, or a different prize, than the total being
                # reconciled -- so the original guard was right to distrust the figure, and
                # wrong only in discarding the round instead of testing it.
                # Admissibility is NON-NEGATIVITY ONLY, deliberately not divisibility: a
                # gap that does not divide by the letter count is the evidence that a
                # wedge pays FLAT, so requiring divisibility here would silently discard
                # every flat observation and leave per-letter looking unopposed.
                cands = []
                for label, g in (("folded", stated - worth_adj - priced),
                                 ("cash-only", stated - priced)):
                    if g >= 0:
                        cands.append((label, g))
                if worth_adj and len({g for _, g in cands}) > 1:
                    dropped["both folding readings admissible -- cannot decide"] += 1
                    continue
                if not cands:
                    dropped["no admissible reading (negative or indivisible)"] += 1
                    continue
                label, gap = cands[0]
                if worth_adj and label == "folded":
                    adjusted[w] += 1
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
        print("%s  (n=%d%s)" % (
            w, len(vals),
            ", %d of them needing a prize-worth subtraction" % adjusted[w]
            if adjusted[w] else ""))
        print("   values seen: %s" % ", ".join(
            "$%d x%d" % (v, c) for v, c in sorted(allv.items())))
        # THE VERDICT BELONGS IN THE DEFAULT OUTPUT, not behind `--raw`. It is the
        # CONCLUSION of this report, and it was reachable only through a flag nobody passes
        # -- so the gift tag's verdict changed from "PER LETTER $1000" to "WORTH $1000 +
        # count x $500" and no ordinary run of this report would have shown it.
        #
        # The denominator differs from the `n=` above ON PURPOSE and both are printed. This
        # line's n counts EVERY observation; the `n=` above counts only those whose gap
        # divides evenly by the letter count, because that is what a per-letter view can
        # use. For the gift tag those are 51 and 35 -- so the summary above is silently
        # missing a third of the evidence, and the missing third is precisely the part that
        # refutes a per-letter reading.
        by_n_all = collections.defaultdict(list)
        for _s, n_, g_ in raw.get(w, []):
            by_n_all[n_].append(g_)
        if by_n_all:
            print("   SHAPE over all %d observation(s): %s"
                  % (sum(len(v) for v in by_n_all.values()), _shape_verdict(by_n_all)))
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
            print("     VERDICT: %s" % _shape_verdict(by_n))
            # PER-SEASON, because an ERA SPLIT is invisible in the pooled view and the
            # pooled view is what made the gift tag look self-contradictory: three count-2
            # residuals of $2,000 and three of $1,000 read as noise when pooled, and as two
            # different rules when dated. Only counts >= 2 are shown -- a count-1 row
            # cannot distinguish flat from per-letter and would pad the table with
            # observations that decide nothing.
            disc = [(s, n_, g) for s, n_, g in raw[w] if n_ >= 2]
            if disc:
                print("     by season, DISCRIMINATING counts only (count >= 2):")
                per_season = collections.defaultdict(list)
                for s_, n_, g_ in disc:
                    per_season[s_].append((n_, g_))
                for s_ in sorted(per_season, key=lambda x: int(x) if str(x).isdigit() else 0):
                    cells = ", ".join(
                        "count=%d gap=$%d (flat $%d / per-letter $%s)"
                        % (n_, g_, g_, "%d" % (g_ // n_) if g_ % n_ == 0 else "n/a")
                        for n_, g_ in sorted(per_season[s_]))
                    print("       S%-3s %s" % (s_, cells))
            print()
        print("=" * 74)
    print("rounds dropped (each would have needed a guess):")
    for k, c in dropped.most_common():
        print("  %-46s %5d" % (k, c))
    return 0


if __name__ == "__main__":
    sys.exit(main())
