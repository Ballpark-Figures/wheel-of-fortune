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
# BOTH `air_date` AND `season` NULL catches the fabricated ones (test recaps, the worked
# example, announcements) -- measured 2026-10-03, the sets were identical then. A text
# match on "test recap" is NOT the test: it also hits two REAL episodes that merely
# mention someone else's.
#
# BUT BOTH-NULL IS NOT THE WHOLE TEST (2026-10-14). The five never-aired tapings below
# carry a SEASON, because the recapper filed them under the rules they used. Among the
# ~188 episodes with a season and no air date, most are real broadcasts with incomplete
# metadata and are KEPT; these five are listed by id because their own text says so.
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

# TAPED BY THE SHOW BUT NEVER AIRED, each saying so outright: the 2012 "Lottery Experience"
# ("the show did [it] (but was never aired)", filed under S29) and the 2017 "Linked Game
# Second Chance Promotion" games 1-4 ("not for broadcast", filed under S34, team payouts, no
# prize puzzle or gift tag). Real play under ALTERED rules, so -- like the fan games -- a
# CONTENT call kept separate (the user's choice, 2026-10-14): dropped by default, and
# `drop_unaired=False` brings them back. Found by census1 shard n2701; all five by URL search.
UNAIRED = {71507, 71556, 71573, 71619, 71654}


def load_calls(path, include_rejected=False, money=None, as_dataframe=True,
               drop_fan_games=True, drop_unaired=True):
    """Rows from a calls CSV, bad rounds dropped unless `include_rejected`.

    `money` optionally narrows further to one `money_status` (e.g. "exact") -- use it when
    a figure you are about to PUBLISH depends on the money being reconciled, rather than
    only on the letters being right.

    NON-BROADCAST episodes are dropped too, and `include_rejected` brings them back with
    everything else. `drop_fan_games=False` keeps the Social Distancing games while still
    dropping the test recaps, because whether a fan game counts as "the show" is a content
    question and not a data one. `drop_unaired=False` likewise keeps the never-aired tapings.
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
                if (eid in NON_BROADCAST or (drop_fan_games and eid in FAN_GAMES)
                    or (drop_unaired and eid in UNAIRED)):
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


RUN = pathlib.Path(__file__).resolve().parent / "data/local/extraction/census1"


def _games(run, drop_fan_games, drop_unaired):
    """The game summaries (`games.py`) for `run`, default episode filter applied."""
    import sys
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
    from games import load_games, keep
    return [g for g in load_games(run) if keep(g, drop_fan_games, drop_unaired)]


def load_bonus_rounds(run=RUN, as_dataframe=True, drop_fan_games=True, drop_unaired=True,
                      games=None):
    """One row per BONUS round the LLM read, with its category and air date.

    Read from the game summaries (`games.py`), which every loader shares.

    THE OUTCOME IS THE LLM'S. `outcome` (`bonus_win` / `bonus_fail`) is read straight from
    the extraction results; the deterministic `bonus_rounds_andynwof.csv` is NOT used, since
    a field produced by pattern-matching is not data (wheel-of-fortune CLAUDE.md). So the
    rows cover only the episodes an LLM has read, not the whole corpus.

    THE CATEGORY IS THE SIDECAR'S (`categories.load_categories`), never the recap's: recaps
    print no bonus category at all, so every value here comes from the Compendium join.
    It is matched through the splitter's bonus round for the episode -- the sidecar is keyed
    on the SPLITTER's label, and the reader's label can differ in decoration. A round with no
    splitter counterpart, or no Compendium entry, gets `category` None, never a guess.

    `air_date` is a date, or NaT for the ~188 real episodes that have a season but no date.
    NON_BROADCAST episodes are dropped; FAN_GAMES too unless `drop_fan_games=False`, and
    UNAIRED unless `drop_unaired=False`. Rounds whose `outcome` is missing are KEPT with
    outcome None, so the caller sees them rather than having them vanish from a denominator.
    `games` takes summaries already loaded, to save loading them twice.
    """
    if games is None:
        games = _games(run, drop_fan_games, drop_unaired)
    rows = []
    for g in games:
        for r in g["rounds"]:
            if r["type"] != "bonus":
                continue
            rows.append({
                "episode_id": g["episode_id"],
                "air_date": g["air_date"],
                "season": g["season"],
                "round_label": r["label"],
                "category": r["category"],
                "category_source": r["category_source"],
                "outcome": r["outcome"],
                "player": r["player"],
                # `prose_answer` is the reader's answer read from the prose; it fills 67 of
                # the 82 bonus rounds whose `answer` is empty, as the validator's does.
                "answer": r["answer"],
                # The board after RSTLNE (only those letters showing on 5,088 of 5,096;
                # the rest are printed with an extra letter and kept as printed).
                "board_before": r["board_before"],
                "picks": r["picks"],
                "wild_card_pick": r["wild_card_pick"],
                "board_after": r["board_after"],
                "said": r["said"],
                "prize_figure": r["prize_figure"],
                "prize_item": r["prize_item"],
                "agent": g["agent"],
            })
    if as_dataframe:
        import pandas as pd
        df = pd.DataFrame(rows)
        df["air_date"] = pd.to_datetime(df["air_date"])
        return df
    return rows


# What each call outcome counts as in `load_regular_calls`: a correct answer is a success,
# an incorrect answer or an incorrect letter a failure. Every other outcome (a correct
# letter, a bought vowel, a spin, a bankrupt, a lose-a-turn) is neither and gets None.
# `repeat` (calling a letter already called) and `timeout` (a Speed-Up turn that ran out)
# are kept apart so a notebook can choose whether they count as failures.
REGULAR_RESULT = {"solve": "success", "wrong_solve": "failure", "miss": "failure",
                  "repeat": "repeat", "timeout": "timeout"}


def attempts(df, repeat_is_failure=False, timeout_is_failure=False):
    """The calls of `load_regular_calls()` that count as an ATTEMPT -- a success (a correct
    solve) or a failure (a wrong answer or a missed letter; a repeated letter and running out
    of time too when asked) -- with `success` True/False. Everything else (a correct letter, a
    Bankrupt, Lose a Turn ...) is neither. Shared by the regular-play and vowels-and-consonants
    notebooks, which both default the two flags to True (the user's call, 2026-10-21)."""
    failures = {'failure'} | ({'repeat'} if repeat_is_failure else set()) \
               | ({'timeout'} if timeout_is_failure else set())
    df = df[df['result'].isin({'success'} | failures)]
    return df.assign(success=df['result'] == 'success')


def regular_round_problem(r):
    """Why a wheel/Speed-Up round's board state can't be trusted at every call, or None.

    The rules `load_regular_calls` keeps rounds by, in the order it reports them."""
    if r["ordering"] != "exact":
        return "ordering not exact"
    if r["crossword"]:
        return "crossword"
    if not r["answer"] or not any("A" <= ch <= "Z" for ch in r["answer"].upper()):
        return "no answer"
    if r["second_puzzle"]:
        return "second puzzle in the round"
    if r["g1"] is not True:
        return "G1 did not pass (or could not run)"
    return None


def load_regular_calls(run=RUN, as_dataframe=True, drop_fan_games=True, drop_unaired=True,
                       report=True, games=None):
    """One row per CALL in a wheel or Speed-Up round the LLM read, with the board as it
    stood just BEFORE that call: `total_letters` in the puzzle and `letters_filled`.

    Read from the game summaries (`games.py`), which every loader shares.

    THE CALLS ARE THE LLM'S, in the order it recorded them. The board before a call is the
    round's answer with every letter an EARLIER call hit in that round showing (plus, for a
    Speed-Up that continues a wheel fragment, the fragment's hits). A letter that appears
    twice fills two spaces; anything that is not A-Z is not a letter.

    The answer is the one the validator gates against (`walk_rounds` substitutes the
    reader's when it differs from answers.csv and fits the printed board; then the carried
    answer, then the reader's `prose_answer`).

    ONLY ROUNDS WHOSE BOARD STATE CAN BE TRUSTED AT EVERY CALL ARE KEPT
    (`regular_round_problem`):
      - `ordering == "exact"` (a `gapped` or `uncertain` round is missing calls or their
        order, so the board before a call is not known);
      - G1 passed in `_round_status.ndjson` (the calls reproduce the printed board);
      - an answer exists, the round is not a crossword (a word set, no single answer), and
        it holds no `second_puzzle` (a second board on the same calls).
    With `report`, prints how many rounds each rule dropped. The summaries hold every round;
    use `games.calls_table` for calls without this filter.

    `category` comes from the categories sidecar (`categories.load_categories`, Compendium
    spelling where it has one), or None when the round has no entry -- never a guess.

    `final_spin` marks a puzzle played (wholly or partly) after the final spin: a Speed-Up
    round, a wheel round whose calls switch to the Speed-Up phase, or a wheel fragment whose
    puzzle continues into the next round's Speed-Up.

    `phase` is the half of the round the call was played in, `"wheel"` or `"speed_up"`:
    the call's own `phase` when the reader marked it, otherwise what the round's type
    implies (spec: "an unmarked call is read as whatever the round's type implies"). In a
    round flagged `holds_both_phases` where the reader marked no call, it is None for every
    call, since which half each call is in is unknown. `continues_fragment` is True on a
    Speed-Up round whose puzzle started in the previous (wheel fragment) round.

    `result` is REGULAR_RESULT's label for the outcome, or None. `round_source` is kept so a
    figure going on screen can restrict to `structure`. `player` is the summary's one
    spelling per player (`build_calls.canonical_players`); `player_as_written` is the
    reader's. `money_status`, `value_applied` and `value_source` are each call's money.
    `wedge`, `token_used` (`WC`, `FS`, `DOUBLE PLAY`) and `flip` (a Mystery Wedge's `won`,
    `lost` or `declined`) are the reader's, per call; `express_boarded` is True on every call
    of a round in which someone boarded the Express (`game["express"]`).
    """
    import collections
    if games is None:
        games = _games(run, drop_fan_games, drop_unaired)
    dropped = collections.Counter()
    kept_rounds = 0
    rows = []
    for g in games:
        for r in g["rounds"]:
            if r["type"] not in ("wheel", "speed_up"):
                continue
            why = regular_round_problem(r)
            if why:
                dropped[why] += 1
                continue
            kept_rounds += 1
            boarded = any(e["round_index"] == r["index"] and e["choice"] == "boarded"
                          for e in g.get("express") or [])
            for c in r["calls"]:
                rows.append({
                    "episode_id": g["episode_id"],
                    "air_date": g["air_date"],
                    "season": g["season"],
                    "round_label": r["label"],
                    "round_type": r["type"],
                    "final_spin": r["final_spin"],
                    "phase": c["phase"],
                    "continues_fragment": r["continues_fragment"],
                    "round_source": r["round_source"],
                    "category": r["category"],
                    "seq": c["seq"],
                    "player": c["player"],
                    "player_as_written": c["player_as_written"],
                    "letter": c["letter"],
                    "outcome": c["outcome"],
                    "result": REGULAR_RESULT.get(c["outcome"]),
                    "total_letters": c["total_letters"],
                    "letters_filled": c["letters_filled"],
                    "answer": r["answer"],
                    "money_status": r["money_status"],
                    "value_applied": c["value_applied"],
                    "value_source": c["value_source"],
                    "wedge": c["wedge"],
                    "token_used": c.get("token_used"),
                    "flip": c.get("flip"),
                    "express_boarded": boarded,
                })
    if report:
        total = kept_rounds + sum(dropped.values())
        print("%d wheel/Speed-Up rounds read by the LLM; %d kept" % (total, kept_rounds))
        for why, n in dropped.most_common():
            print("  %5d dropped: %s" % (n, why))
    if as_dataframe:
        import pandas as pd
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
          and int(r["episode_id"]) in (NON_BROADCAST | FAN_GAMES | UNAIRED)]
    print("  non-broadcast  %d row(s) from %d episode(s) -- test recaps, fan games and a "
          "worked example and never-aired tapings, all of which RECONCILE"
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
