#!/usr/bin/env python3
"""How many Phase-2 rounds SWALLOW a neighbouring round, and what does that cost?

An extraction agent found `$2K Tossup` in ep 66113 carrying the whole of Round 1 -- a
Crossword round with 17 calls, its own grid and its own answer -- inside a round typed
`toss_up`. The spec tells agents to skip `toss_up`, so following it LITERALLY drops a
complete, self-reconciling wheel round and nothing reports the loss: the round record
exists, it is just the wrong type, so no coverage counter fires.

That is the worst failure shape available -- invisible, and it costs CALLS, which are
the product. This measures how often it happens before the full run pays for it.

THE DETECTOR IS STRUCTURAL, NOT TEXTUAL, and it works at the EPISODE level: a merge does
not merely make one round fat, it makes a whole round DISAPPEAR. ep 66113 carries no
`Round 1` entry anywhere -- just two toss-ups, Mystery, PP/Express and Speed-Up -- so the
signature is an episode with FEWER WHEEL ROUNDS THAN ITS SEASON'S NORM, corroborated by
an over-long toss-up body or a toss-up carrying more boards than its label's puzzles.

**A FIRST VERSION OF THIS SCRIPT ALSO TESTED `known_answers` and reported ZERO hits,
including on ep 66113, which demonstrably has two.** That field is added by
`export_for_extraction.rounds_for` when it joins `answers.csv`; it does not exist on a
`structure.ndjson` round at all, so the check could never fire. It is recorded here
because a clean zero from a signal that CANNOT fire reads exactly like good news.

The season norm is the season's own MODE, not a typed constant, because the wheel-round
count genuinely changes across eras. Deliberately NOT keyed on prose wording ("Crossword",
"Round 1"): a toss-up's prose legitimately mentions the round that follows it, whereas a
round that is structurally absent is absent.

This only MEASURES. Repairing a merge means re-splitting Phase 2, which is a change to
how rounds are built and therefore the user's call.
"""
import argparse
import collections
import json
import pathlib
import re
import sys

BASE = pathlib.Path(__file__).resolve().parent.parent
SRC = BASE / "data" / "local" / "andynwof" / "structure.ndjson"

# How many puzzles a toss-up label announces. Anything not listed is treated as 1, which
# is the conservative direction: it can only UNDER-report a merge, never invent one.
_MULTI = ((r"\btriple\b", 3), (r"\bdouble\b", 2))


def expected_puzzles(label):
    lab = (label or "").lower()
    for rx, n in _MULTI:
        if re.search(rx, lab):
            return n
    return 1


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", default=str(SRC))
    ap.add_argument("--show", type=int, default=15, help="example rounds to print")
    args = ap.parse_args()

    eps = [json.loads(l) for l in open(args.src, encoding="utf-8")]

    # The body-length threshold comes from the corpus, not from a typed constant: the
    # 99th percentile of ordinary toss-up bodies. A round past it is unusual BY THE
    # STANDARD OF ITS OWN TYPE, which is the only defensible cutoff available.
    lens = sorted(len(r.get("body") or "")
                  for ep in eps for r in ep.get("rounds") or []
                  if r.get("type") == "toss_up")
    if not lens:
        sys.exit("no toss_up rounds found in %s" % args.src)
    p50 = lens[len(lens) // 2]
    p99 = lens[min(len(lens) - 1, int(len(lens) * 0.99))]

    def n_wheel(ep):
        return sum(1 for r in ep.get("rounds") or []
                   if r.get("type") in ("wheel", "speed_up"))

    # The season's own MODE is the norm. A typed constant would be wrong in both
    # directions: the wheel-round count genuinely changes across eras, so a fixed 4
    # would flag whole early seasons and a fixed 3 would hide modern merges.
    by_season = collections.defaultdict(list)
    for ep in eps:
        by_season[ep.get("season")].append(n_wheel(ep))
    norm = {s: collections.Counter(v).most_common(1)[0][0] for s, v in by_season.items()}

    flags = collections.Counter()
    hits = []
    for ep in eps:
        season = ep.get("season")
        want_rounds = norm.get(season, 0)
        got = n_wheel(ep)
        short = want_rounds - got
        if short <= 0:
            continue
        # Corroboration from the toss-ups: a swallowed round makes one of them fat.
        fat = []
        for r in ep.get("rounds") or []:
            if r.get("type") != "toss_up":
                continue
            boards = r.get("boards") or r.get("board_states") or []
            if isinstance(boards, str):
                boards = [boards]
            body = r.get("body") or ""
            why = []
            if len(body) > p99:
                why.append("body %d chars (p99 %d)" % (len(body), p99))
            if len(boards) > expected_puzzles(r.get("label")) + 1:
                why.append("%d boards for %d puzzle(s)"
                           % (len(boards), expected_puzzles(r.get("label"))))
            if why:
                fat.append("%s: %s" % (r.get("label"), "; ".join(why)))
        key = ("short %d wheel round(s), WITH a fat toss-up" if fat
               else "short %d wheel round(s), no fat toss-up") % short
        flags[key] += 1
        hits.append((ep.get("id"), season, want_rounds, got, fat))

    print("episodes                  %6d" % len(eps))
    print("toss_up rounds            %6d   body p50 %d  p99 %d" % (len(lens), p50, p99))
    print("\nseason norm (modal wheel+speed_up rounds per episode):")
    for s in sorted(x for x in norm if x is not None):
        print("  S%-3s %d" % (s, norm[s]), end="")
    print()
    corroborated = [h for h in hits if h[4]]
    print("\nEPISODES SHORT OF THEIR SEASON NORM   %5d  (%.2f%%)"
          % (len(hits), 100.0 * len(hits) / max(len(eps), 1)))
    print("  ...of those, WITH a fat toss-up     %5d  (%.2f%% of all episodes)"
          % (len(corroborated), 100.0 * len(corroborated) / max(len(eps), 1)))
    print("\nby signal:")
    for k, c in flags.most_common():
        print("  %-46s %5d" % (k, c))
    print("\nA short episode with NO fat toss-up is more likely a genuinely short show")
    print("(a special, a pre-empted taping) than a merge. The corroborated rows are the")
    print("ones worth reading; neither figure is a repair, only a count.\n")
    print("examples (corroborated):")
    for eid, season, want_rounds, got, fat in corroborated[:args.show]:
        print("  ep%-8s S%-4s %d of %d wheel rounds | %s"
              % (eid, season, got, want_rounds, "; ".join(fat)[:78]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
