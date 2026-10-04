"""Does a standings 'cash & <prize>' figure INCLUDE the prize's stated worth?

RULES.md asserted it does NOT, on the strength of one unexamined example. This
measures it instead, over every transition the corpus states enough about.

Standings sit at the END of a round's body, so a transition spans two rounds:
the last standings line of round N-1 and the last of round N.

For a player who gains a prize in round N, four printed numbers decide it:
  old    their figure in the round N-1 standings
  won    the round figure credited to them in round N ("solve ... for $N")
  worth  the prize's stated value in round N ("<PRIZE> worth $M")
  new    their figure in the round N standings, now carrying the prize name

Exactly one equation can hold:
  FOLDED    new == old + won + worth
  SEPARATE  new == old + won
Neither holding is reported as UNDECIDED and never forced either way.

ADJUDICATED 2026-10-02, and the answer is ERA-SPLIT:

    S21 onward    FOLDED -- 87 of 88 decided transitions, 98.9%, with the lone exception
                  worth a read but not enough to move it. SAFE TO RELY ON.
    S10-S15       GENUINELY MIXED -- 16 folded against 26 separate. NOT a single rule, so
                  any money claim resting on prize folding in that era is unsafe.
    S16-S20       ONE decided observation in the whole window. No basis either way.

A HYPOTHESIS TESTED AND REFUTED HERE, so nobody spends the effort again: an extraction shard
proposed that the early-era mixture is really a consistent rule in disguise -- that the ROUND
figure excludes the worth while the STANDINGS include it, and that the apparent `SEPARATE`
cases are ones where the worth is already inside the round figure. If so, the round figure's
WORDING should predict the verdict: `$N cash & trip` presents one combined figure, `for $N and
the SURPRISE` presents cash with the prize beside it.

It does not predict it. Crossed against the verdict, S10-S15 splits FOLDED 13 cash-only / 3
combined and SEPARATE 21 cash-only / 5 combined -- both wordings on both sides, in nearly the
same ratio. The cross-tab is printed below so the refutation stays visible rather than being
re-derived.
"""
import json
import pathlib
import re
import sys
from collections import Counter

CORPUS = str(pathlib.Path(__file__).resolve().parent.parent / "data" / "local" / "andynwof" / "structure.ndjson")
MONEY = r"\$([\d,]+(?:\.\d+)?|\d+(?:\.\d+)?K)"


def money(s):
    s = s.replace(",", "")
    return int(float(s[:-1]) * 1000) if s.endswith("K") else int(float(s))


STANDING = re.compile(r"([A-Z][A-Za-z'&.\- ]{0,28}?):\s*" + MONEY + r"([^|/\n]*)")
WORTH = re.compile(r"worth " + MONEY)
SOLVE = re.compile(
    r"(?:solve[sd]?|reads|IDed|named|takes it|got it|guesses)[^.$\n]{0,90}?for " + MONEY
)

# Tails that are tokens/markers, not prizes.
TOKENS = {"MDW", "WC", "FS", "MW", "DP", "PP", "cash", "prizes", "and", "prize",
          "MILLION", "1M", "$1M", "MDW lost", "WC lost"}


def prize_tail(tail):
    tail = tail.strip().lstrip("&,").strip()
    if not tail:
        return []
    parts = [p.strip() for p in re.split(r"&|,|\band\b|/", tail) if p.strip()]
    return [p for p in parts
            if p not in TOKENS and not p.startswith("$") and not p.lower() == "cash"]


def last_standings(body):
    """The last standings line in a round body, as {name: (figure, prizes)}."""
    best = None
    for line in body.split("\n"):
        line = line.strip()
        if "$" not in line or ":" not in line:
            continue
        hits = STANDING.findall(line)
        if len(hits) >= 2:
            best = {n.strip(): (money(v), prize_tail(t)) for n, v, t in hits}
    return best


# One figure presented as cash AND prize together, as against cash with the prize named
# beside it. See the refuted hypothesis in the module docstring.
_COMBINED = re.compile(r"\$[\d,]+\s*(?:cash)?\s*(?:&|and)\s*(?!the\b)[A-Za-z]", re.I)


def main():
    verdicts = Counter()
    by_season = {}
    cross = Counter()
    cases = []
    for raw in open(CORPUS):
        ep = json.loads(raw)
        season = ep.get("season")
        prev = None
        for rnd in ep.get("rounds", []):
            body = rnd.get("body") or ""
            cur = last_standings(body)
            worths = WORTH.findall(body)
            sm = SOLVE.search(body)
            if prev and cur and len(worths) == 1 and sm:
                worth, won = money(worths[0]), money(sm.group(1))
                for name, (new_v, tail) in cur.items():
                    if not tail or name not in prev:
                        continue
                    old_v, old_tail = prev[name]
                    if old_tail:
                        continue          # already held a prize; worth already counted
                    folded, separate = old_v + won + worth, old_v + won
                    if new_v == folded and new_v != separate:
                        v = "FOLDED"
                    elif new_v == separate and new_v != folded:
                        v = "SEPARATE"
                    elif new_v == folded == separate:
                        continue
                    else:
                        v = "UNDECIDED"
                    verdicts[v] += 1
                    if v != "UNDECIDED":
                        d = by_season.setdefault(season, Counter())
                        d[v] += 1
                        # The round figure's WORDING, kept so the refuted hypothesis above
                        # stays testable rather than becoming folklore.
                        sent = body[max(0, sm.start() - 60):sm.end() + 70]
                        wording = "COMBINED" if _COMBINED.search(sent) else "CASH_ONLY"
                        era = ("S10-S15" if (season or 0) <= 15
                               else "S16-S20" if (season or 0) <= 20 else "S21+")
                        cross[(era, v, wording)] += 1
                        if len(cases) < 12:
                            cases.append(
                                "  %-8s ep %-7s S%-3s %-11s %6d + %5d %s %5d = %6d"
                                % (v, ep.get("id", "?"), season, name[:11], old_v, won,
                                   "+" if v == "FOLDED" else "| ignores", worth, new_v))
            if cur:
                prev = cur
    total = verdicts["FOLDED"] + verdicts["SEPARATE"]
    print("Decided transitions: %d" % total)
    for k in ("FOLDED", "SEPARATE"):
        print("  %-9s %5d  (%.1f%%)"
              % (k, verdicts[k], 100.0 * verdicts[k] / total if total else 0.0))
    print("  %-9s %5d  (neither equation holds; not forced)"
          % ("UNDECIDED", verdicts["UNDECIDED"]))
    if by_season:
        print("\nBy season (FOLDED/SEPARATE), to test whether it changed over time:")
        for s in sorted(k for k in by_season if k is not None):
            c = by_season[s]
            print("  S%-3s %3d / %-3d" % (s, c["FOLDED"], c["SEPARATE"]))
    if cross:
        print("\nERA x VERDICT x ROUND-FIGURE WORDING -- the refuted hypothesis, kept testable.")
        print("If the wording predicted the verdict, each era would show one wording per row.")
        print("  %-9s %-9s %-10s %5s" % ("era", "standings", "round fig", "n"))
        for k in sorted(cross):
            print("  %-9s %-9s %-10s %5d" % (k[0], k[1], k[2], cross[k]))
        tot = {}
        for (era, v, _w), n in cross.items():
            tot.setdefault(era, Counter())[v] += n
        print("\n  ADJUDICATION by era:")
        for era in sorted(tot):
            f, s = tot[era]["FOLDED"], tot[era]["SEPARATE"]
            n = f + s
            verdict = ("FOLDED -- safe to rely on" if n >= 20 and f / n >= 0.95
                       else "MIXED -- NOT a single rule; do not rely on folding here"
                       if n >= 20 else "too few decided observations to say anything")
            print("    %-9s %3d folded / %-3d separate  ->  %s" % (era, f, s, verdict))
    if cases:
        print("\nSample decided cases:")
        print("\n".join(cases))
    return 0


if __name__ == "__main__":
    sys.exit(main())
