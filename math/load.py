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


# ---------------------------------------------------------------------------------------
# NON-BROADCAST EPISODES. The source hosts records that are about the SITE rather than
# about the show, and they sit in `structure.ndjson` beside real episodes: test recaps its
# contributors wrote to try out a new editor, fan games played over video call, a sub
# recapper's worked example, and a few staffing/scheduling announcements.
#
# **THEY PASS EVERY MONEY GATE.** ep51825's `GT` and `BANKRUPT TRASH` both close to the
# dollar -- it is internally consistent because it was invented to be. A record that FAILS
# is harmless; a fabricated one that RECONCILES is not, and no internal-consistency check
# can ever see it.
#
# THE DISCRIMINATOR IS EXACT AND NEEDS NO TEXT MATCHING: every one has BOTH `air_date` and
# `season` null, and every both-null episode is one of these. Measured over all 6,394
# episodes 2026-10-03 -- the two sets are identical. A text match on "test recap" is NOT
# the test: it also hits two REAL episodes that merely mention someone else's.
#
# NB 188 episodes lack an air date but HAVE a season. Those are real episodes with
# incomplete metadata and are KEPT. Only both-null is non-broadcast.
NON_BROADCAST = {
    # test recaps -- 11 episodes, 87 rounds of invented gameplay
    38590, 47669, 49956, 51213, 51341, 51499, 51825, 51950, 54634, 58159, 108654,
    # "JP's Recap Example" -- a sub recapper demonstrating the format, 8 rounds
    9908,
    # site announcements, 0 rounds each (harmless, listed for completeness)
    31533, 58508, 121321, 172640,
    # a recap of a DIFFERENT show, "25 Words or Less" (May 16, 2024), found by census1
    # shard n203 on 2026-10-07; the only one in the corpus by title search
    152186,
}

# SEPARATE on purpose, because it is a CONTENT call and not a data one: the "WoF Social
# Distancing Edition" games are genuine Wheel of Fortune play -- fans and former
# contestants over video call -- but they are not the syndicated TV show. 4 episodes,
# 20 rounds. Dropped by default with the rest; flip `drop_fan_games=False` to keep them.
FAN_GAMES = {58208, 58226, 58236, 58244}


def load_calls(path, include_rejected=False, money=None, as_dataframe=True,
               drop_fan_games=True):
    """Rows from a calls CSV, bad rounds dropped unless `include_rejected`.

    `money` optionally narrows further to one `money_status` (e.g. "exact") -- use it when
    a figure you are about to PUBLISH depends on the money being reconciled, rather than
    only on the letters being right.

    NON-BROADCAST episodes are dropped too, and `include_rejected` brings them back with
    everything else. `drop_fan_games=False` keeps the Social Distancing games while still
    dropping the test recaps, because whether a fan game counts as "the show" is a content
    question and not a data one.
    """
    rows = []
    with pathlib.Path(path).open(encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            if not include_rejected:
                if r.get("verification") in REJECT_VERIFICATION:
                    continue
                if r.get("money_status") in REJECT_MONEY:
                    continue
                try:
                    eid = int(r.get("episode_id"))
                except (TypeError, ValueError):
                    eid = None
                if eid in NON_BROADCAST or (drop_fan_games and eid in FAN_GAMES):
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


RESULTS = pathlib.Path(__file__).resolve().parent / "data/local/extraction/census1/results"
STRUCT = pathlib.Path(__file__).resolve().parent / "data/local/andynwof/structure.ndjson"


def load_bonus_rounds(results=RESULTS, struct=STRUCT, as_dataframe=True,
                      drop_fan_games=True):
    """One row per BONUS round the LLM read, with its category and air date.

    THE OUTCOME IS THE LLM'S. `outcome` (`bonus_win` / `bonus_fail`) is read straight from
    the extraction results; the deterministic `bonus_rounds_andynwof.csv` is NOT used, since
    a field produced by pattern-matching is not data (wheel-of-fortune CLAUDE.md). So the
    rows cover only the episodes an LLM has read, not the whole corpus.

    THE CATEGORY IS THE SIDECAR'S (`categories.load_categories`), never the recap's: recaps
    print no bonus category at all, so every value here comes from the Compendium join.
    It is matched through the splitter's bonus round for the episode -- the sidecar is keyed
    on the SPLITTER's label, and the reader's label can differ in decoration. A round with no
    splitter counterpart, or no Compendium entry, gets `category` None, never a guess.

    `air_date` is a string `YYYY-MM-DD`, or None for the ~188 real episodes that have a
    season but no date. NON_BROADCAST episodes are dropped; FAN_GAMES too unless
    `drop_fan_games=False`. Rounds whose `outcome` is missing are KEPT with outcome None, so
    the caller sees them rather than having them vanish from a denominator.
    """
    import json
    import sys
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
    from categories import load_categories
    from validate_extraction import _norm_label

    cats = load_categories()
    meta, struct_bonus = {}, {}
    with pathlib.Path(struct).open(encoding="utf-8") as fh:
        for line in fh:
            d = json.loads(line)
            meta[d["id"]] = (d.get("air_date"), d.get("season"))
            struct_bonus[d["id"]] = [r.get("label") for r in (d.get("rounds") or [])
                                     if r.get("type") == "bonus"]

    rows = []
    for p in sorted(pathlib.Path(results).glob("*_task_*.json")):
        res = json.loads(p.read_text(encoding="utf-8"))
        eid = res.get("episode_id")
        if eid in NON_BROADCAST or (drop_fan_games and eid in FAN_GAMES):
            continue
        air_date, season = meta.get(eid, (None, None))
        labels = struct_bonus.get(eid, [])
        for rnd in res.get("rounds") or []:
            if rnd.get("type") != "bonus":
                continue
            # The one splitter bonus round when there is exactly one; otherwise the label
            # that normalises the same, and failing that, none.
            if len(labels) == 1:
                slabel = labels[0]
            else:
                hits = [l for l in labels if _norm_label(l) == _norm_label(rnd.get("label"))]
                slabel = hits[0] if len(hits) == 1 else None
            c = cats.get((eid, slabel, 0)) if slabel is not None else None
            rows.append({
                "episode_id": eid,
                "air_date": air_date,
                "season": season,
                "round_label": rnd.get("label"),
                "category": (c or {}).get("category"),
                "category_source": (c or {}).get("source"),
                "outcome": rnd.get("outcome"),
                "player": rnd.get("player"),
                # `prose_answer` is the reader's answer read from the prose; it fills 67 of
                # the 82 bonus rounds whose `answer` is empty, as the validator's does.
                "answer": rnd.get("answer") or rnd.get("prose_answer"),
                # The board after RSTLNE (only those letters showing on 5,088 of 5,096;
                # the rest are printed with an extra letter and kept as printed).
                "board_before": rnd.get("board_before"),
                "picks": rnd.get("picks"),
                "wild_card_pick": rnd.get("wild_card_pick"),
                "board_after": rnd.get("board_after"),
                "said": rnd.get("said"),
                "prize_figure": rnd.get("prize_figure"),
                "prize_item": rnd.get("prize_item"),
                "agent": res.get("agent"),
            })
    if as_dataframe:
        try:
            import pandas as pd
        except ImportError:
            return rows
        df = pd.DataFrame(rows)
        df["air_date"] = pd.to_datetime(df["air_date"])
        return df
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
    nb = [r for r in allr
          if str(r.get("episode_id")).isdigit()
          and int(r["episode_id"]) in (NON_BROADCAST | FAN_GAMES)]
    print("  non-broadcast  %d row(s) from %d episode(s) -- test recaps, fan games and a "
          "worked example, all of which RECONCILE and none of which are the show"
          % (len(nb), len({r["episode_id"] for r in nb})))
    for field in ("verification", "money_status", "round_source"):
        seen = {}
        for r in allr:
            seen[r.get(field)] = seen.get(r.get(field), 0) + 1
        print("  %-14s %s" % (field, dict(sorted(seen.items()))))


if __name__ == "__main__":
    import sys
    for p in sys.argv[1:]:
        describe(p)
