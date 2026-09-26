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
"""
import json
import re
import sys
from collections import Counter

CORPUS = "data/local/andynwof/structure.ndjson"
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


def main():
    verdicts = Counter()
    by_season = {}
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
    if cases:
        print("\nSample decided cases:")
        print("\n".join(cases))
    return 0


if __name__ == "__main__":
    sys.exit(main())
