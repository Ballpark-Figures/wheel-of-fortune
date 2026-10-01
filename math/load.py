#!/usr/bin/env python3
"""Load the extraction dataset with the KNOWN-BAD rounds already filtered out.

`build_calls.py` labels every row with two independent verdicts, and its own header has
always said not to use the bad ones -- but the rows go in regardless, so the only thing
between a known-wrong round and a published number was a comment in a file that nobody
writing a notebook ever opens. This makes the filter the DEFAULT and the override explicit.

TWO verdicts, because they answer different questions and conflating them is how a wrong
number gets called verified:

  `verification`   the LETTERS and the turn order. `verified_exact` means the board
                   reproduces from the calls and the ordering is exact. It says NOTHING
                   about money.
  `round_source`  WHERE THE ROUND CAME FROM. `structure` means the splitter produced it,
                  so its answer and boards are independent of the extractor. `recovered`
                  means the splitter ABSORBED it into a neighbour and only the extractor
                  saw it -- the calls are real, but the round's answer and boards came
                  from the extractor too, so its gates are self-consistent rather than
                  independently checked. NOT rejected by default, for the same reason
                  `money_status: derived` is not: unverified is not the same as wrong.
                  A figure going on screen should restrict to `structure`.

  `money_status`   the MONEY, separately. `exact` reconciles against the recap's own
                   total; `unreconciled` was checked and does not add up; `not_checked`
                   could not be examined (about half of all rounds, since many recaps
                   print no comparable total); `known_wrong` carries a letter multiplier
                   the money path does not apply.

So "the letters are right and the money is unverified" is the true state of most rounds,
and it is now sayable.

Usage:
    from load import load_calls
    df = load_calls("math/data/shared/calls.csv")          # analysis-ready
    df = load_calls(path, include_rejected=True)           # everything, to inspect
    df = load_calls(path, money="exact")                   # only reconciled money
"""

import csv
import pathlib

# Rounds whose LETTERS are not trustworthy. `abandoned` means the extractor declined;
# `contradicted` means it claimed complete and the board disagreed.
REJECT_VERIFICATION = frozenset(("contradicted", "abandoned"))
# Rounds whose MONEY is known bad. `not_checked` is NOT here: unverified is not wrong, and
# excluding it would throw away about half the corpus for no reason.
REJECT_MONEY = frozenset(("known_wrong",))


def load_calls(path, include_rejected=False, money=None, as_dataframe=True):
    """Rows from a calls CSV, bad rounds dropped unless `include_rejected`.

    `money` optionally narrows further to one `money_status` (e.g. "exact") -- use it when
    a figure you are about to PUBLISH depends on the money being reconciled, rather than
    only on the letters being right.
    """
    rows = []
    with pathlib.Path(path).open(encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            if not include_rejected:
                if r.get("verification") in REJECT_VERIFICATION:
                    continue
                if r.get("money_status") in REJECT_MONEY:
                    continue
            if money is not None and r.get("money_status") != money:
                continue
            rows.append(r)
    if as_dataframe:
        try:
            import pandas as pd
        except ImportError:
            return rows
        return pd.DataFrame(rows)
    return rows


def describe(path):
    """What a load would keep and drop, so the filter is never invisible."""
    allr = load_calls(path, include_rejected=True, as_dataframe=False)
    kept = load_calls(path, as_dataframe=False)
    rounds = {(r["episode_id"], r["round_label"]) for r in allr}
    kept_rounds = {(r["episode_id"], r["round_label"]) for r in kept}
    print("%s\n  rows   %d -> %d kept (%d dropped)"
          % (path, len(allr), len(kept), len(allr) - len(kept)))
    print("  rounds %d -> %d kept (%d dropped)"
          % (len(rounds), len(kept_rounds), len(rounds) - len(kept_rounds)))
    for field in ("verification", "money_status", "round_source"):
        seen = {}
        for r in allr:
            seen[r.get(field)] = seen.get(r.get(field), 0) + 1
        print("  %-14s %s" % (field, dict(sorted(seen.items()))))


if __name__ == "__main__":
    import sys
    for p in sys.argv[1:]:
        describe(p)
