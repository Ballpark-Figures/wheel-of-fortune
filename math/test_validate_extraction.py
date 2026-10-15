#!/usr/bin/env python3
"""Tests for the validator's own reasoning, not for any extraction.

The case that motivated `board_inconsistent` is real and is kept here verbatim: the
first trial batch after the board-coverage fix had exactly one G1 failure left, and it
was not an extraction error at all -- the recap had printed a nine-cell board for an
eight-letter word. A gate that charges a source defect to the agent sends the next
person to re-read prose that was never wrong.
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from validate_extraction import board_inconsistent  # noqa: E402

FAILS = 0


def check_is(label, got, want):
    """Exact comparison. `check` below is substring-based, for reason strings."""
    global FAILS
    if got != want:
        FAILS += 1
        print("FAIL %s\n  got  %r\n  want %r" % (label, got, want))


def check(label, got, want):
    global FAILS
    ok = (got == want) if want is None else (want in (got or ""))
    if not ok:
        FAILS += 1
        print("FAIL %s\n  got  %r\n  want %r" % (label, got, want))


# The measured case: episode 156856's Mystery Round. DRENCHED is eight letters and the
# recap printed nine cells, lighting an E that BEACHES shows blank twice over.
check("156856 as printed",
      board_inconsistent("SUN-DRENCHED BEACHES",
                         "S _ N - D R _ E N C H _ D    _ _ A C H _ S"),
      "19 cells for a 18-letter answer")
check("156856 as it must actually have been",
      board_inconsistent("SUN-DRENCHED BEACHES",
                         "S _ N - D R _ N C H _ D    _ _ A C H _ S"),
      None)

# A letter is revealed at EVERY occurrence or none -- the physical board has no way to
# light one E and not the other.
check("split reveal", board_inconsistent("BEACHES E", "_ E A C H _ S _"),
      "E revealed at one occurrence and blank at another")
check("wrong letter in a cell", board_inconsistent("BEACHES", "_ X A C H E S"),
      "board shows 'X' where the answer has 'E'")

# Ordinary boards must not trip it, revealed or blank.
check("clean partial", board_inconsistent("HAPPY SMILING FACES",
                                          "_ A P P Y S _ I L I N G F A C E S"), None)
check("clean full", board_inconsistent("BEACHES", "B E A C H E S"), None)
check("clean empty", board_inconsistent("BEACHES", "_ _ _ _ _ _ _"), None)
# Punctuation and digits are part of the puzzle, not separators to be eaten.
check("apostrophe and digits",
      board_inconsistent("IT'S 5 O'CLOCK", "_ T ' S 5 O ' C L O C _"), None)

# Nothing to check against is not a failure.
check("no answer", board_inconsistent(None, "_ E A C H _ S"), None)
check("no board", board_inconsistent("BEACHES", None), None)


# --- G7, the money gate ------------------------------------------------------------
# Nothing checked money before, and two convention errors reached the spec because of
# it. The cases below are exactly the ones that were got wrong in the wild.
from validate_extraction import _g7, _call_money  # noqa: E402


def money(**kw):
    base = {"outcome": "hit", "value": None, "value_form": None, "count": 1,
            "player": "A"}
    base.update(kw)
    return base


def g7(calls, stated, **extra):
    notes = []
    er = {"calls": calls, "stated_totals": stated}
    er.update(extra)
    return _g7({}, er, notes), notes


# `leading` is the call's TOTAL; `trailing` is PER LETTER. Reading the second as the
# first is the 4,180-call error, and G7 is what would have caught it.
check_is("leading counts once",
      g7([money(letter="T", value=1100, value_form="leading", count=2)],
         [{"player": "A", "amount": 1100}])[0], True)
check_is("trailing multiplies by the count",
      g7([money(letter="S", value=600, value_form="trailing", count=3)],
         [{"player": "A", "amount": 1800}])[0], True)
check_is("...and catches it when the form is wrong",
      g7([money(letter="C", value=5000, value_form="leading", count=3)],
         [{"player": "A", "amount": 15000}])[0], False)

# A bought vowel costs $250; a FREE PLAY one costs nothing. That was the 12-to-3 split.
check_is("a bought vowel costs 250",
      g7([money(letter="E", outcome="buy_vowel_hit"),
          money(letter="T", value=900, value_form="leading")],
         [{"player": "A", "amount": 650}])[0], True)
check_is("a FREE PLAY vowel costs nothing",
      g7([money(letter="E", outcome="buy_vowel_hit", wedge="FREE PLAY"),
          money(letter="T", value=900, value_form="leading")],
         [{"player": "A", "amount": 900}])[0], True)
check_is("a bankrupt banks nothing on its own",
      g7([money(letter=None, outcome="bankrupt")],
         [{"player": "A", "amount": 0}])[0], True)

# A wedge whose cash the recap never writes makes the round unreconcilable. Agents
# flagged several of exactly this shape; it must be n/a, never a failure.
check_is("an unvalued prize wedge makes the round n/a",
      g7([money(letter="N", wedge="GIFT TAG")],
         [{"player": "A", "amount": 1000}])[0], None)
# And with no stated total there is nothing to check against.
check_is("no stated total, nothing to check",
      g7([money(letter="T", value=900, value_form="leading")], None)[0], None)


# --- G8, the state machine --------------------------------------------------------
# Every other gate checks something WITHIN a round. G8 checks that the state the recap
# reports follows from the actions recorded -- the gap where two rules about what is at
# stake sat wrong for days with no gate noticing. The oracle is the standings line,
# parsed deterministically and never shown to the agent.
from validate_extraction import _g8  # noqa: E402


def stand(**kw):
    return [{"player": k, "cash": v, "holdings": [], "prize": None}
            for k, v in kw.items()]


_round = {"calls": [
    {"player": "Ann", "letter": "T", "value": 900, "value_form": "leading",
     "count": 1, "outcome": "hit"},
    {"player": "Ann", "letter": "E", "outcome": "buy_vowel_hit", "count": 1},
    {"player": "Ann", "letter": None, "outcome": "solve", "count": 0},
]}
# Solving is the ONLY way banked cash grows: the solver rises by the round, the others
# do not move at all.
check_is("solver banks exactly the round, others unchanged",
         _g8(stand(Ann=1000, Bob=500), stand(Ann=1650, Bob=500), _round, []), True)
check_is("a non-solver gaining money is a state violation",
         _g8(stand(Ann=1000, Bob=500), stand(Ann=1650, Bob=900), _round, []), False)
check_is("the solver gaining the WRONG amount is a violation",
         _g8(stand(Ann=1000, Bob=500), stand(Ann=9999, Bob=500), _round, []), False)
# Banked cash must never fall -- nothing takes it, per RULES.md.
check_is("banked cash falling is a violation",
         _g8(stand(Ann=1000, Bob=500), stand(Ann=1650, Bob=100), _round, []), False)
# A standings figure naming a prize may have the prize's VALUE folded in, so it cannot
# be compared as cash.
_prized = [{"player": "Ann", "cash": 9000, "holdings": [], "prize": "Maui"}]
check_is("a prize-carrying standings line is n/a",
         _g8(_prized, _prized, _round, []), None)
# Nothing to compare against.
check_is("no standings, nothing to check", _g8(None, stand(Ann=1), _round, []), None)
check_is("an unpriced round is n/a",
         _g8(stand(Ann=0), stand(Ann=500),
             {"calls": [{"player": "Ann", "letter": "T", "value": None,
                         "wedge": "GIFT TAG", "count": 1, "outcome": "hit"}]}, []), None)


# --- G9, token provenance ----------------------------------------------------------
# The mirror of G1: G1 asks what explains a letter on the BOARD, G9 asks what explains a
# token on a player's LEDGE. A holding nobody acquired means a call was dropped, and no
# other gate can see it -- the letters, the board and the money can all be consistent
# while the game state quietly diverges.
from validate_extraction import _g9, tokens_from_calls  # noqa: E402


def holding(player, *toks):
    return [{"player": player, "cash": 0, "holdings": list(toks), "prize": None}]


check_is("a holding with an acquisition passes",
         _g9(holding("Ann", "WC"), {"ann": {"WC"}}, []), True)
check_is("a holding nobody acquired fails",
         _g9(holding("Ann", "WC"), {"ann": set()}, []), False)
check_is("acquiring more than the standings mention is fine",
         _g9(holding("Ann", "WC"), {"ann": {"WC", "FS"}}, []), True)
# The standings NOT naming a token is not evidence of anything -- the recaps mention a
# holding when it is dramatic and omit it otherwise. Only the positive direction counts.
check_is("standings with no holdings at all are n/a",
         _g9([{"player": "Ann", "cash": 100, "holdings": [], "prize": None}], {}, []),
         None)
check_is("no standings, nothing to check", _g9(None, {}, []), None)

# A token is only COLLECTED on a correct letter; landing and missing gets nothing.
check_is("landing on the Wild Card and hitting collects it",
         dict(tokens_from_calls({"calls": [
             {"player": "Ann", "letter": "C", "outcome": "hit", "wedge": "WC"}]})),
         {"ann": {"WC"}})
check_is("landing on it and MISSING collects nothing",
         dict(tokens_from_calls({"calls": [
             {"player": "Ann", "letter": "C", "outcome": "miss", "wedge": "WC"}]})),
         {})
# Spending one equally proves the player had it.
check_is("spending a token proves possession",
         dict(tokens_from_calls({"calls": [
             {"player": "Ann", "letter": "F", "outcome": "hit", "token_used": "WC"}]})),
         {"ann": {"WC"}})

# A CATEGORY BONUS FOLDED INTO THE ROUND FIGURE. These three exist because the only real
# instance in the corpus is n/a for an unrelated reason (it is a `gapped` round), so the
# fix would otherwise ship unverified -- and the negative controls are the point: a fix
# that excuses a round unconditionally would pass the first check alone.
def _folded(fold, attempt):
    rnd = {"type": "wheel", "label": "Mystery Round", "known_answer": None,
           "prose": "that's another $4,750 for her", "board_states": []}
    er = {"label": "Mystery Round", "ordering": "exact",
          "calls": [{"player": "Jodi", "letter": "T", "value": 1750,
                     "value_form": "leading", "count": 1, "outcome": "hit",
                     "penalty_waived": False},
                    {"player": "Jodi", "letter": None, "value": None,
                     "value_form": None, "count": 0, "outcome": "solve",
                     "penalty_waived": False}],
          "stated_totals": [{"player": "Jodi", "kind": "solve", "amount": 4750}],
          "category_bonus": {"question": "where was the show set",
                             "folded_into_round_figure": fold,
                             "attempts": [attempt]}}
    return _g7(rnd, er, [], season=22)

_PAID = {"player": "Jodi", "said": "Iowa", "correct": True, "paid": True, "amount": 3000}
check_is("a bonus folded into the figure reconciles", _folded(True, _PAID), True)
check_is("the same round UNfolded still fails by the bonus",
         _folded(False, _PAID), False)
# Results written before the 2026-10-03 `won` -> `correct`/`paid` split must keep working,
# or every existing run silently loses its bonuses.
check_is("the legacy `won` key is still read",
         _folded(True, {"player": "Jodi", "said": "Iowa", "won": True,
                        "amount": 3000}), True)
# An unpaid attempt contributes nothing, however the figure is flagged.
check_is("a MISSED bonus is not subtracted",
         _folded(True, {"player": "Jodi", "said": "Iowa", "correct": False,
                        "paid": False, "amount": None}), False)

# THE SAME LETTER BONUS, in all three notations RULES.md records. The agent supplies
# `sl_bonus` because `value_form` can only distinguish two of the three -- a letters-only
# total looks identical to a bonus-inclusive one.
def _sl(**kw):
    c = {"player": "A", "letter": "B", "outcome": "hit", "count": 3}
    c.update(kw)
    return _call_money(c, season=38)[0]

check_is("a bonus-INCLUSIVE total is not double-counted",
         _sl(value=5000, value_form="leading", count=5, sl_bonus=0), 5000)
check_is("a PER-LETTER rate gets the bonus once (ep31608's S39 row)",
         _sl(value=700, value_form="trailing", sl_bonus=1000), 3100)
check_is("a letters-only total with the bonus stated BESIDE it",
         _sl(value=1800, value_form="leading", sl_bonus=1000), 2800)
# The negative controls matter more than the positives: a round with no `sl_bonus` must
# price byte-identically to before, or every existing run's money moves. And 41 measured
# pre-S32 rounds need NO bonus, so it must never be applied by default.
check_is("no sl_bonus leaves a trailing call unchanged",
         _sl(value=700, value_form="trailing"), 2100)
check_is("no sl_bonus leaves a leading call unchanged",
         _sl(value=1800, value_form="leading"), 1800)

# THE AGENT'S `prizes` LIST AS THE FOLD'S WITNESS. The prose pattern it replaces had a
# documented misfire -- it subtracted the round's single `worth $N` from whoever's figure
# carried the `cash &` wording, even when the prize was someone else's or nobody's. These
# four pin both directions.
def _fold(prizes, prose="Ann solves for $8,000 cash & a trip"):
    rnd = {"type": "wheel", "label": "PP Round", "prose": prose,
           "known_answer": None, "board_states": []}
    er = {"label": "PP Round", "ordering": "exact",
          "calls": [{"player": "Ann", "letter": "T", "value": 1000,
                     "value_form": "leading", "count": 1, "outcome": "hit",
                     "penalty_waived": False},
                    {"player": "Ann", "letter": None, "value": None,
                     "value_form": None, "count": 0, "outcome": "solve",
                     "penalty_waived": False}],
          "stated_totals": [{"player": "Ann", "kind": "solve", "amount": 8000}],
          "prizes": prizes}
    return _g7(rnd, er, [], season=38)

_TRIP = {"item": "trip", "figure": 7000, "player": "Ann", "state": "won"}
check_is("a prize this player WON folds out of their figure", _fold([_TRIP]), True)
# The negative controls are the point: a worth nobody banked must never be credited.
check_is("a MISSED landing's worth is not credited",
         _fold([dict(_TRIP, state="missed")]), False)
check_is("a worth won by SOMEONE ELSE is not credited",
         _fold([dict(_TRIP, player="Bob")]), False)
check_is("with no prizes list the prose path is unchanged",
         _fold([], "Ann solves for $8,000 cash & a trip worth $7,000"), True)

import recap_parse as rp  # noqa: E402
from validate_extraction import house_floor  # noqa: E402

# TEAM DETECTION reads the STANDINGS roster, which lives on a STRUCTURE round and never on
# a task round -- so is_team_episode(task["rounds"]) was unconditionally False and the
# $2,000 team floor from S23 was never applied. These exist because the fix is currently
# INERT: measured across all 746 team rounds in the extracted runs, not one changes verdict,
# so nothing in the data would catch a regression.
# A REAL standings line from ep39356, whose contestants are literally S&W, J&C and the
# Laminacks. Copied verbatim rather than invented: the first version of this fixture made
# the format up and the test failed for that reason alone.
_TEAM_STRUCT = [{"label": "Round 1", "type": "wheel",
                 "body": "S&W: $3K/J&C: $23,300 cash & trips WC/Laminacks: $5K"}]
check_is("a roster of team names is a team episode",
         rp.is_team_episode(_TEAM_STRUCT), True)
check_is("a task round carries no standings, so it cannot decide team-ness",
         rp.is_team_episode([{"label": "Round 1", "type": "wheel"}]), False)
# And the floor itself must differ, or sourcing team-ness correctly would buy nothing.
check_is("the S23+ team floor doubles the era floor",
         (house_floor(24, "the house minimum", team=True),
          house_floor(24, "the house minimum", team=False)), (2000, 1000))
# Before S23 it must NOT double -- two shards found two-person teams paid the plain floor.
check_is("before S23 a team is paid the plain era floor",
         house_floor(16, "the house minimum", team=True)
         == house_floor(16, "the house minimum", team=False), True)

# A MYSTERY-WEDGE FLIP, priced from the CALL's own `flip` field. wedge_cash used to refuse
# the wedge whenever the PROSE mentioned flipping, because round-level prose cannot say which
# call the flip belongs to nor whether it won -- and pricing it that way invented $10,000 in
# ep468. The `flip` field makes it attributable, so the refusal now applies only when the call
# does NOT carry one. That last clause is what these tests exist to pin.
from validate_extraction import wedge_cash  # noqa: E402

_FLIPPY = "he goes for it and flips the Mystery Wedge"
check_is("a WON flip pays $10,000 flat from S23",
         wedge_cash("MW", 1, 38, _FLIPPY, flip="won"), (10000, True))
check_is("the count does NOT multiply it",
         wedge_cash("MW", 3, 38, _FLIPPY, flip="won"), (10000, True))
# Before S23 a won flip paid a PRIZE, so there is no cash to credit -- crediting $10,000
# there would invent money, and crediting the face would too.
check_is("before S23 a won flip pays no CASH",
         wedge_cash("MW", 1, 21, _FLIPPY, flip="won"), (0, True))
check_is("a LOST flip earns nothing; the separate bankrupt carries the loss",
         wedge_cash("MW", 2, 38, _FLIPPY, flip="lost"), (0, True))
# A DECLINED flip keeps the FACE, so it must fall through to the ordinary era value.
check_is("a DECLINED flip keeps the era face, per letter",
         wedge_cash("MW", 2, 38, _FLIPPY, flip="declined"), (2000, True))
# THE PROTECTION: no `flip` on the call means unattributable, so still REFUSED. ep468 is a
# single MW hit whose prose trips the regex and which closes with the wedge paying nothing.
check_is("prose mentioning a flip with NO flip field is still refused",
         wedge_cash("MW", 1, 38, _FLIPPY), (None, False))
check_is("and with no flip prose at all the face applies as before",
         wedge_cash("MW", 2, 38, "an ordinary round"), (2000, True))

# AN EXPRESS RUN: the landing carries EXPRESS, the rest of the run is `spun: false` with no
# wedge (spec). Run consonants price at $1,000/occurrence; a vowel stays -$250; a spun call,
# or another player, ends the run.
from validate_extraction import mark_express_runs
_xr = {"calls": [
    {"player": "A", "letter": "T", "outcome": "hit", "count": 2, "wedge": "EXPRESS"},
    {"player": "A", "letter": "S", "outcome": "hit", "count": 3, "spun": False},
    {"player": "A", "letter": "E", "outcome": "buy_vowel_hit", "count": 1, "spun": False},
    {"player": "A", "letter": "R", "outcome": "hit", "count": 1, "spun": False},
    {"player": "B", "letter": "N", "outcome": "hit", "count": 1},
    {"player": "B", "letter": "L", "outcome": "hit", "count": 1, "spun": False}]}
mark_express_runs(_xr)
_xc = _xr["calls"]
check_is("an Express-run consonant prices at $1,000 a letter",
         _call_money(_xc[1], season=41), (3000, True))
check_is("a later run consonant too", _call_money(_xc[3], season=41), (1000, True))
check_is("a run vowel is still bought at $250", _call_money(_xc[2], season=41), (-250, True))
check_is("a spun call by another player is not in the run",
         _call_money(_xc[4], season=41), (0, False))
check_is("a spun:false call with no landing before it is not priced",
         _call_money(_xc[5], season=41), (0, False))

_xb = {"calls": [
    {"player": "A", "letter": "T", "outcome": "hit", "count": 1, "wedge": "EXPRESS"},
    {"player": "A", "letter": "O", "outcome": "miss", "count": 0, "spun": False},
    {"player": "A", "letter": None, "outcome": "bankrupt", "count": 0},
    {"player": "B", "letter": "O", "outcome": "miss", "count": 0}]}
mark_express_runs(_xb)
check_is("the vowel that crashes the Express is not charged",
         _call_money(_xb["calls"][1], season=41), (0, True))
check_is("an ordinary vowel miss still costs $250",
         _call_money(_xb["calls"][3], season=41), (-250, True))

# A BANKRUPT SPLITS THE ROUND: a `lost` figure is the stretch ending at the bankrupt, a
# `solve` the stretch after it. ep31612's shape: lost $2,750, then $1,450 more earned.
_bk = [money(letter="S", value=1000, value_form="leading"),
       money(letter="T", value=1750, value_form="leading"),
       {"player": "A", "outcome": "bankrupt", "letter": None},
       money(letter="L", value=1450, value_form="leading")]
check_is("a lost figure closes against the stretch before the bankrupt",
         g7(_bk, [{"player": "A", "kind": "lost", "amount": 2750}])[0], True)
check_is("lost + solve close against their own stretches",
         g7(_bk, [{"player": "A", "kind": "lost", "amount": 2750},
                  {"player": "A", "kind": "solve", "amount": 1450}])[0], True)
check_is("...and a wrong solve still fails",
         g7(_bk, [{"player": "A", "kind": "lost", "amount": 2750},
                  {"player": "A", "kind": "solve", "amount": 1500}])[0], False)
check_is("...and a lost figure matching no stretch still fails",
         g7(_bk, [{"player": "A", "kind": "lost", "amount": 2000}])[0], False)

from validate_extraction import _round_numbers, top_dollar
check_is("a stated round number wins over position",
         _round_numbers({"rounds": [{"label": "T-U", "type": "tossup"},
                                    {"label": "Round 3", "type": "wheel"},
                                    {"label": "Mystery Round", "type": "wheel"}]}),
         {"Round 3": 3, "Mystery Round": 2})
check_is("Top Dollar R1 / R3 / R4 at S40", [top_dollar(1, 40), top_dollar(3, 40), top_dollar(4, 40)],
         [2500, 3500, 5000])
check_is("Top Dollar before S18 is not priced", top_dollar(2, 17), None)
check_is("a TD call prices at its round's value",
         _call_money({"player": "A", "letter": "S", "outcome": "hit", "count": 2,
                      "wedge": "TD", "_round_no": 2}, season=41), (7000, True))
check_is("EC is $1,000 a letter", _call_money({"player": "A", "letter": "S", "outcome": "hit",
         "count": 2, "wedge": "EC"}, season=43), (2000, True))
check_is("HOME pays nothing per letter", _call_money({"player": "A", "letter": "S",
         "outcome": "hit", "count": 2, "wedge": "HOME"}, season=40), (0, True))

# A FIGURE MAY CARRY A PRIZE'S WORTH, per the reader's `prizes`.
_pz = [money(letter="S", value=1500, value_form="leading"),
       {"player": "A", "outcome": "solve", "letter": None}]
check_is("a solve figure carrying a won prize's worth closes",
         g7(_pz, [{"player": "A", "kind": "solve", "amount": 9500}],
            prizes=[{"player": "A", "figure": 8000, "state": "won"}])[0], True)
check_is("...but not with a prize someone ELSE won",
         g7(_pz, [{"player": "A", "kind": "solve", "amount": 9500}],
            prizes=[{"player": "B", "figure": 8000, "state": "won"}])[0], False)
check_is("...nor a MISSED prize",
         g7(_pz, [{"player": "A", "kind": "solve", "amount": 9500}],
            prizes=[{"player": "A", "figure": 8000, "state": "missed"}])[0], False)
check_is("a bankrupted prize does not fold into a SOLVE figure",
         g7(_pz, [{"player": "A", "kind": "solve", "amount": 9500}],
            prizes=[{"player": "A", "figure": 8000, "state": "bankrupted"}])[0], False)

# A SAME LETTER BONUS on a wedge-priced call is added (it used to be dropped).
check_is("sl_bonus is added to an Express-run consonant",
         _call_money({"player": "A", "letter": "S", "outcome": "hit", "count": 1,
                      "_express_run": True, "sl_bonus": 1000}, season=40), (2000, True))
check_is("sl_bonus is added to a derived value",
         _call_money({"player": "A", "letter": "S", "outcome": "hit", "count": 1,
                      "value_derived": 700, "sl_bonus": 1000}, season=40), (1700, True))

check_is("a $10K plate at S35 is $10,000 plus the $500 space per letter",
         wedge_cash("$10K PRIZE", 2, 35), (11000, True))
check_is("...and stays unpriced outside S34-S36", wedge_cash("$10K PRIZE", 2, 40), (None, False))

# A SHOPPING SPREE's published worth folds when the reader recorded none ($6,000 S33-S36).
_ss = {"calls": [{"player": "A", "letter": "S", "outcome": "hit", "count": 1, "wedge": "SS"},
                 {"player": "A", "outcome": "solve", "letter": None}],
       "stated_totals": [{"player": "A", "kind": "solve", "amount": 6500}]}
check_is("a S34 spree solve carrying its $6,000 worth closes", _g7({}, _ss, [], season=34), True)
check_is("...but not at S41, where no worth is wired", _g7({}, _ss, [], season=41), False)

# The two minority notations: a gift tag's $1,000 left out of the figure; a charged crash vowel.
_gt = {"calls": [{"player": "A", "letter": "S", "outcome": "hit", "count": 1, "wedge": "GIFT TAG"},
                 {"player": "A", "outcome": "solve", "letter": None}],
       "stated_totals": [{"player": "A", "kind": "solve", "amount": 500}]}
check_is("a solve figure that leaves the gift tag's $1,000 out closes", _g7({}, _gt, [], season=40), True)
_gt["stated_totals"][0]["amount"] = 700
check_is("...but a figure off by something else still fails", _g7({}, _gt, [], season=40), False)

# A SAME-WEEK worth folds only for a player holding a prize with no worth recorded.
_sw = {"calls": [{"player": "A", "letter": "S", "outcome": "hit", "count": 1, "value": 900,
                  "value_form": "leading"}, {"player": "A", "outcome": "solve", "letter": None}],
       "stated_totals": [{"player": "A", "kind": "solve", "amount": 6951}],
       "prizes": [{"player": "A", "state": "won", "figure": None}], "_week_worths": {6051}}
check_is("a same-week worth closes a figure for a player holding an unpriced prize",
         _g7({}, _sw, [], season=33), True)
_sw["prizes"] = []
check_is("...but not for a player holding no prize", _g7({}, _sw, [], season=33), False)

# `xN up`: the player's round money is multiplied by N.
from validate_extraction import mark_bank_multipliers
_bx = {"calls": [{"player": "A", "letter": "T", "outcome": "hit", "count": 1, "value": 700,
                  "value_form": "leading"},
                 {"player": "A", "letter": "Y", "outcome": "hit", "count": 3,
                  "note": "'three Y's to x4 up'"}]}
mark_bank_multipliers(_bx, 32)
check_is("'x4 up' after $700 prices the call at $2,100", _call_money(_bx["calls"][1], season=32), (2100, True))
_by = {"calls": [{"player": "A", "letter": "Y", "outcome": "hit", "count": 3, "note": "'x4 up'"}]}
mark_bank_multipliers(_by, 32)
check_is("...and with no money before it, stays unpriced", _call_money(_by["calls"][0], season=32), (0, False))

# G8: the solver may bank a won prize's worth, or be lifted to the house minimum.
from validate_extraction import _g8
_g8r = {"calls": [{"player": "Ann", "letter": "S", "outcome": "hit", "count": 1, "value": 1250,
                   "value_form": "leading"}, {"player": "Ann", "outcome": "solve", "letter": None}],
        "prizes": [{"player": "Ann", "state": "won", "figure": 6000}]}
_b = [{"player": "Ann", "cash": 1000}, {"player": "Bo", "cash": 500}]
check_is("G8: a won trip folded into the standings closes",
         _g8(_b, [{"player": "Ann", "cash": 8250}, {"player": "Bo", "cash": 500}], _g8r, [], season=35), True)
check_is("G8: ...but a gain matching nothing still fails",
         _g8(_b, [{"player": "Ann", "cash": 8000}, {"player": "Bo", "cash": 500}], _g8r, [], season=35), False)

# Prize wedges pay $500 a letter from S30; the 1/2 CAR / 1/2 KIA plates from S29.
check_is("a trip letter at S29 pays $0", wedge_cash("HAWAII", 2, 29), (0, True))
check_is("a trip letter at S30 pays $500", wedge_cash("HAWAII", 2, 30), (1000, True))
check_is("a 1/2 CAR letter at S29 pays $500", wedge_cash("1/2 CAR", 2, 29), (1000, True))

# G4 team labels: one pair in either order is one name; full names match initials only
# when unique; two DIFFERENT teams sharing initials are never merged (ep19728).
from validate_extraction import first_name, resolve_name, _su_rate
check_is("Christina/Maria and Maria/Christina are one team",
         first_name("Christina/Maria"), first_name("Maria/Christina"))
check_is("J&L and L&J are one team", first_name("J&L"), first_name("L&J"))
check_is("Casey & Jordan and Chris & Jamie stay two teams",
         first_name("Casey & Jordan") != first_name("Chris & Jamie"), True)
check_is("a box's full names resolve to the reader's initials",
         resolve_name(first_name("Andrew & Kristin"), {first_name("A&K"), first_name("Volpes")}),
         first_name("A&K"))
check_is("...but not when two teams share those initials",
         resolve_name(first_name("Casey & Jordan"), {first_name("C&J"), first_name("Chris & Jamie")}),
         first_name("Casey & Jordan"))
check_is("a short form resolves to its one long form",
         resolve_name("matt", {"matthew", "kristin"}), "matthew")
check_is("...and stays unresolved when two names extend it",
         resolve_name("chris", {"christina", "christian"}), "chris")

# Colour-named teams (ep1406): the reader's map is used only if it is a rotation of the
# intro order, which runs from the toss-up winner in stage order red, yellow, blue.
from validate_extraction import team_colour_alias, colour_key
_callers = {first_name(x) for x in ("C&M", "C&B", "Boys")}
_ok = {"team_colours": {"red": "Boys", "yellow": "C&M", "blue": "C&B"},
       "intro_order": ["C&M", "C&B", "Boys"]}
check_is("a colour map that rotates the intro order is used",
         team_colour_alias(_ok, _callers)[0][colour_key(first_name("yellow girls"))],
         first_name("C&M"))
_bad = {"team_colours": {"red": "C&B", "yellow": "C&M", "blue": "Boys"},
        "intro_order": ["C&M", "C&B", "Boys"]}
check_is("...one that does not is refused", team_colour_alias(_bad, _callers)[0], {})
check_is("`reds` and `red boys` are both red",
         (colour_key(first_name("reds")), colour_key(first_name("red boys"))), ("red", "red"))

# WORKED-OUT VALUES (2026-10-11): a skipped stretch's money on its gap marker prices the
# round -- as DERIVED -- and the board-recovered letters inside it are not counted twice.
from validate_extraction import has_derived
import build_calls as _B
_gap_ok = [money(letter="T", value=900, value_form="leading"),
           {"outcome": "gap", "player": "A", "value_derived": 1500,
            "derivation": "stated 2400 - 900 T = 1500"},
           money(letter="S", in_gap=True),
           {"outcome": "solve", "player": "A", "letter": None}]
check_is("a worked-out gap prices the round",
         g7(_gap_ok, [{"player": "A", "amount": 2400}], ordering="gapped")[0], True)
check_is("...and it is labelled derived, not exact",
         _B.money_status({}, {"calls": _gap_ok, "ordering": "gapped",
                              "stated_totals": [{"player": "A", "amount": 2400}]}), "derived")
check_is("a gap with no worked-out money keeps the round unchecked",
         g7([money(letter="T", value=900, value_form="leading"), {"outcome": "gap"}],
            [{"player": "A", "amount": 2400}], ordering="gapped")[0], None)
check_is("a worked-out gap with no arithmetic is refused",
         g7([{"outcome": "gap", "player": "A", "value_derived": 1500}],
            [{"player": "A", "amount": 1500}], ordering="gapped")[0], False)
check_is("a derived prize worth marks the round derived",
         has_derived({"calls": [], "prizes": [{"figure": 4000, "figure_source": "derived"}]}),
         True)
check_is("...a printed one does not",
         has_derived({"calls": [], "prizes": [{"figure": 4000}]}), False)

# House-minimum wordings census1 n15 readers found missed; a non-floor amount is not one.
from validate_extraction import house_minimum_applied
check_is("'bumped to the $2K minimum' is a floor lift",
         bool(house_minimum_applied("solved for $1K bumped to the $2K minimum")), True)
check_is("'w/ the $2K minimum they just won' is a floor lift",
         bool(house_minimum_applied("a SHARK TANK TOP w/ the $2K minimum they just won")), True)
check_is("'w/ the $1,500 minimum' is not (no era has a $1,500 floor)",
         house_minimum_applied("We end the week w/ the $1,500 minimum"), None)
# G8: a team lifted to the $2,000 floor from a $1,900 solve banks $2,000.
_tm = {"calls": [{"player": "L&Y", "letter": "T", "outcome": "hit", "count": 1,
                  "value": 1900, "value_form": "leading"},
                 {"player": "L&Y", "outcome": "solve", "letter": None}]}
check_is("G8: a team lifted from $1,900 to the $2K floor passes",
         _g8([{"player": "L&Y", "cash": 0}, {"player": "Bros", "cash": 0}],
             [{"player": "L&Y", "cash": 2000}, {"player": "Bros", "cash": 0}], _tm, [],
             rnd={"prose": "for the house minimum"}, season=25), True)

# Same-week identity: a round worth joins only the SAME prize by its item words.
from validate_extraction import _item_tokens
_a, _b = (_item_tokens("LastMinuteTravel.com travel gift certificate"),
          _item_tokens("$4K travel GC"))
check_is("'$4K travel GC' is the travel gift certificate", _b <= _a and len(_b) >= 3, True)
_s, _v = (_item_tokens("LastMinuteTravel.com trip to SYDNEY, AUSTRALIA"),
          _item_tokens("LastMinuteTravel.com trip to VENICE, ITALY"))
check_is("two different trips from one sponsor do not match",
         _s <= _v or _v <= _s, False)
check_is("two gift tags do not match (under 3 words)",
         len(_item_tokens("SpaFinder.com gift tag") & _item_tokens("RICARDO luggage gift tag")) >= 3,
         False)

# G8 across toss-ups: the stake from the label, the winner from the reader's correct buzz.
from validate_extraction import tossup_money, bridge_tossups
check_is("a $3K toss-up pays its winner 3000",
         tossup_money({"label": "$3K Tossup", "buzzes": [
             {"player": "Esme", "outcome": "correct_buzz"}]}), {"esme": 3000})
check_is("a toss-up with no stake in its label cannot be priced",
         tossup_money({"label": "Triple Toss-Up", "buzzes": []}), None)
_won = [{"player": "Lou", "outcome": "correct_buzz"}]
check_is("an S18 `Toss-Up #2` pays $1,000",
         tossup_money({"label": "Toss-Up #2: PERSON", "buzzes": _won}, 18), {"lou": 1000})
check_is("without a season the same label stays unpriced",
         tossup_money({"label": "Toss-Up #2: PERSON", "buzzes": _won}), None)
check_is("a numbered toss-up outside S18 is not guessed",
         tossup_money({"label": "Toss-Up #1", "buzzes": _won}, 25), None)
check_is("a 2003 tiebreaker toss-up paid nothing",
         tossup_money({"label": "Tiebreaker Toss-Up", "buzzes": _won}, 20), {"lou": 0})
# Triple Toss-Up and Fortune Frenzy: priced from the reader's `puzzles`.
from validate_extraction import multi_tossup_money
def _pz(*who):
    return [{"buzzes": [{"player": w, "outcome": "correct_buzz"}] if w else []} for w in who]
check_is("an S39+ Triple Toss-Up sweep pays $10,000",
         multi_tossup_money({"label": "Triple Toss-Up", "puzzles": _pz("Stan", "Stan", "Stan")}, 40),
         {"stan": 10000})
check_is("an S38 sweep pays 3 x $2,000, no bonus",
         multi_tossup_money({"label": "Triple Toss-Up", "puzzles": _pz("Stan", "Stan", "Stan")}, 38),
         {"stan": 6000})
check_is("a split Triple Toss-Up pays $2,000 a puzzle",
         multi_tossup_money({"label": "Triple Toss-Up", "puzzles": _pz("Stan", "Erica", "Stan")}, 42),
         {"stan": 4000, "erica": 2000})
check_is("two puzzles solved by one player is not a sweep",
         multi_tossup_money({"label": "Triple Toss-Up", "puzzles": _pz("Stan", None, "Stan")}, 42),
         {"stan": 4000})
check_is("a Triple Toss-Up recorded with two puzzles cannot be priced",
         multi_tossup_money({"label": "Triple Toss-Up", "puzzles": _pz("Stan", "Stan")}, 42), None)
check_is("a Fortune Frenzy pays $1,000 a puzzle",
         multi_tossup_money({"label": "Fortune Frenzy", "puzzles": _pz("Austin", "Austin", "Beth")}, 44),
         {"austin": 2000, "beth": 1000})
check_is("no season, no era rule",
         multi_tossup_money({"label": "Triple Toss-Up", "puzzles": _pz("Stan", "Stan", "Stan")}, None), None)
_order = ["PP Round", "$3K Tossup", "Round 4"]
_types = {"PP Round": "wheel", "$3K Tossup": "toss_up", "Round 4": "wheel"}
_st = {"PP Round": [{"player": "Esme", "cash": 1000}, {"player": "Beth", "cash": 2100}],
       "Round 4": [{"player": "Esme", "cash": 4000}, {"player": "Beth", "cash": 4700}]}
_res = {"rounds": [{"label": "$3K Tossup", "buzzes": [
    {"player": "Esme", "outcome": "correct_buzz"}]}]}
_cands = bridge_tossups(_order, _types, 2, _st, _res)
check_is("the bridge offers the toss-up money as in, and as not yet in, the standings",
         sorted(c[0]["cash"] for c in _cands), [1000, 4000])
# The game's last standings lift a finisher below the floor to it (ep1554's Teddy).
_r4 = {"calls": [{"player": "Lydia", "letter": "S", "outcome": "hit", "count": 1,
                  "value": 2000, "value_form": "leading"},
                 {"player": "Lydia", "outcome": "solve", "letter": None}]}
check_is("G8: the end-of-game floor lifts a $0 non-solver to $1,000 in the last round",
         _g8([{"player": "Lydia", "cash": 3000}, {"player": "Teddy", "cash": 0}],
             [{"player": "Lydia", "cash": 5000}, {"player": "Teddy", "cash": 1000}], _r4, [],
             season=30, final=True), True)
check_is("...but not in an earlier round",
         _g8([{"player": "Lydia", "cash": 3000}, {"player": "Teddy", "cash": 0}],
             [{"player": "Lydia", "cash": 5000}, {"player": "Teddy", "cash": 1000}], _r4, [],
             season=30, final=False), False)

check_is("a worked-out pre-S30 gift tag at the rule's $1,000 is rule-priced, not derived",
         has_derived({"calls": [], "prizes": [{"item": "SpaFinder.com gift tag",
                                              "figure": 1000, "figure_source": "derived"}]},
                     season=23), False)
check_is("...but not at S30+, nor at another amount",
         (has_derived({"calls": [], "prizes": [{"item": "gift tag", "figure": 1000,
                                               "figure_source": "derived"}]}, season=31),
          has_derived({"calls": [], "prizes": [{"item": "gift tag", "figure": 1250,
                                               "figure_source": "derived"}]}, season=23)),
         (True, True))

check_is("a worked-out category bonus marks the round derived",
         has_derived({"calls": [], "category_bonus": {"attempts": [
             {"player": "A", "paid": True, "amount": 3000, "amount_source": "derived",
              "derivation": "standings 1600 to 4600"}]}}), True)

# A won Mystery Wedge flip paid a prize until 2005-10-03, cash after (check.py mw-flip).
from validate_extraction import wedge_cash
check_is("a won flip at S23 pays $10,000 cash", wedge_cash("MW", 1, 23, flip="won"), (10000, True))
check_is("...priced as the prize era before the switch date", wedge_cash("MW", 1, 22, flip="won"),
         (0, True))

# G8: a reader's `Mary Ann` is the standings' `Ann`.
_ma = {"calls": [{"player": "Mary Ann", "letter": "T", "outcome": "hit", "count": 1,
                  "value": 2000, "value_form": "leading"},
                 {"player": "Mary Ann", "outcome": "solve", "letter": None}]}
check_is("G8: a two-word first name matches the standings' second word",
         _g8([{"player": "Ann", "cash": 1000}, {"player": "Chad", "cash": 0}],
             [{"player": "Ann", "cash": 3000}, {"player": "Chad", "cash": 0}], _ma, [],
             season=20), True)

# G10: a Free Play rule explanation is not a speed-up rate (ep1220).
check_is("Free Play's '$500 each' is not a speed-up rate",
         _su_rate("Free Play: he/she may call any letter (including vowels; consonants are "
                  "worth $500 each) or solve."), None)
check_is("...while a real rate statement still is",
         _su_rate("Final spin: consonants are worth $900") is not None, True)


# A `lost` figure that folds a bankrupted prize, for a player who bankrupts and plays on
# (ep59057: `lost $4,050 cash & scooter` = an $850 stretch + the $3,200 scooter).
_lp = {"calls": [{"player": "A", "letter": "N", "outcome": "hit", "count": 1, "value": 850,
                  "value_form": "leading"},
                 {"player": "A", "outcome": "bankrupt", "letter": None},
                 {"player": "A", "letter": "R", "outcome": "hit", "count": 1, "value": 900,
                  "value_form": "leading"}],
       "stated_totals": [{"player": "A", "kind": "lost", "amount": 4050}],
       "prizes": [{"player": "A", "state": "bankrupted", "figure": 3200}]}
check_is("a lost figure = a pre-bankrupt stretch + the bankrupted prize closes",
         _g7({}, _lp, [], season=19), True)
_lp["prizes"] = []
check_is("...but not without the prize recorded", _g7({}, _lp, [], season=19), False)

# The speed-up rate's "$1,300 minimum" is not the house floor (ep64696).
check_is("a speed-up rate minimum is skipped when reading the stated floor",
         house_floor(19, "Consonants were worth the $1,300 minimum. Vicki IDed it for "
                         "the $500 house minimum."), 500)


# A paid Puzzler inside a round figure (ep45135) and in the standings; a won pot in G8.
_pz = {"calls": [{"player": "A", "letter": "S", "outcome": "hit", "count": 1, "value": 2450,
                  "value_form": "leading"}, {"player": "A", "outcome": "solve", "letter": None}],
       "stated_totals": [{"player": "A", "kind": "round", "amount": 5450}],
       "second_puzzle": {"player": "A", "won": True, "amount": 3000}}
check_is("a round figure holding the paid Puzzler closes", _g7({}, _pz, [], season=17), True)
check_is("...and G8 banks it", _g8([{"player": "A", "cash": 0}], [{"player": "A", "cash": 5450}],
                                   _pz, [], season=17), True)
_pz["second_puzzle"]["won"] = False
check_is("...but not a Puzzler the player missed", _g7({}, _pz, [], season=17), False)
_pot = {"calls": [{"player": "A", "letter": "S", "outcome": "hit", "count": 1, "value": 1000,
                   "value_form": "leading"}, {"player": "A", "outcome": "solve", "letter": None}],
        "stated_totals": [{"player": "A", "kind": "jackpot_pot", "amount": 7550}]}
check_is("G8 banks a won jackpot pot the reader recorded",
         _g8([{"player": "A", "cash": 0}], [{"player": "A", "cash": 8550}], _pot, [], season=17),
         True)
from validate_extraction import house_minimum_applied
check_is("'all she got is the $500 minimum' is a house minimum",
         bool(house_minimum_applied("so all she got is the $500 minimum.")), True)
check_is("...but a speed-up rate is not",
         bool(house_minimum_applied("Consonants were worth the $1,300 minimum.")), False)


# A carried_answer the splitter got wrong yields to the reader's board-fitting answer (ep45186).
from validate_extraction import validate_round
_rnd = {"label": "Jackpot Round", "type": "wheel", "carried_answer": "DERMATOLOGIST",
        "board_states": ["TUNA & ICE CREAM SANDWICH"]}
_er = {"prose_answer": "TUNA & ICE CREAM SANDWICH",
       "calls": [{"player": "A", "letter": "T", "outcome": "hit", "count": 1}]}
_g1, _g2, _n = validate_round(_rnd, _er)
check_is("a wrong carried_answer yields to the reader's board-fitting answer",
         any("ANSWER CONFLICT resolved" in n for n in _n), True)


# An unnamed floor: the figure is exactly the era floor and the calls earned less (ep48048).
_uf = {"calls": [{"player": "A", "letter": "Y", "outcome": "hit", "count": 1, "value": 250,
                  "value_form": "leading"}, {"player": "A", "outcome": "solve", "letter": None}],
       "stated_totals": [{"player": "A", "kind": "solve", "amount": 500}]}
check_is("a solve stated at exactly the era floor closes without the word 'minimum'",
         _g7({}, _uf, [], season=14), True)
_uf["stated_totals"][0]["amount"] = 600
check_is("...but any other shortfall still fails", _g7({}, _uf, [], season=14), False)


# DOUBLE PLAY: a landing pays $0; a spent token doubles the spin; the printed-doubled notation still closes.
_dp = {"calls": [{"player": "A", "letter": "N", "outcome": "hit", "count": 1, "wedge": "DOUBLE PLAY"},
                 {"player": "A", "letter": "S", "outcome": "hit", "count": 2, "value": 300,
                  "value_form": "trailing", "token_used": "DOUBLE PLAY"},
                 {"player": "A", "outcome": "solve", "letter": None}],
       "stated_totals": [{"player": "A", "kind": "solve", "amount": 1200}]}
check_is("a spent DOUBLE PLAY doubles the spin and the landing pays $0", _g7({}, _dp, [], season=13), True)
_dp["stated_totals"][0]["amount"] = 600
check_is("...and the undoubled notation still closes", _g7({}, _dp, [], season=13), True)
_dp["stated_totals"][0]["amount"] = 900
check_is("...but nothing else does", _g7({}, _dp, [], season=13), False)


# G9: a group label in the standings is not a player that dropped an acquisition (ep69167).
from validate_extraction import _g9
check_is("a group label holding a token someone acquired is explained",
         _g9([{"player": "Ladies", "holdings": ["FS"]}], {"donna": {"FS"}}, []), True)
check_is("...but a named player still needs their own acquisition",
         _g9([{"player": "Joy", "holdings": ["FS"]}], {"donna": {"FS"}}, []), False)

from validate_extraction import _g12  # noqa: E402
_mw = {"calls": [{"outcome": "hit", "letter": "N", "value": 1000, "count": 2,
                  "value_form": "trailing"}]}
check_is("G12: a $1K per-letter hit in an S32 Mystery Round is no longer convicted "
         "(the Mystery Wedge face makes both readings real, so the gate stays silent)",
         _g12({"label": "Mystery Round"}, _mw, [], season=32), None)
check_is("G12: the same hit in an ordinary S32 round still fails -- no $1,000 space",
         _g12({"label": "Round 2"}, _mw, [], season=32), False)

_sl = {"calls": [{"outcome": "hit", "letter": "B", "value": 2500, "count": 3,
                  "value_form": "earned", "sl_bonus": 0}]}
check_is("G12: an S43 SL total with the $1K bonus inside is tested on its letters' $1,500",
         _g12({"label": "Round 1"}, _sl, [], season=43), True)
_sl0 = {"calls": [dict(_sl["calls"][0], sl_bonus=1000, value=1500)]}
check_is("G12: the same round written WITHOUT the bonus is unchanged",
         _g12({"label": "Round 1"}, _sl0, [], season=43), True)
_slo = {"calls": [{"outcome": "hit", "letter": "T", "value": 1600, "count": 2,
                   "value_form": "earned", "sl_bonus": 0}]}
check_is("G12: an SL round's OTHER call with sl_bonus 0 is still read as two $800s (ep89)",
         _g12({"label": "Mystery Round"}, _slo, [], season=33), True)
_mc = lambda note, n, season=43: _call_money({"outcome": "hit", "letter": "T", "count": n,
                                               "value": None, "wedge": "MULTIPLIER",
                                               "note": note}, season=season)
check_is("MULTIPLIER: 4 T's at 4X pay $16,000 (ep167847)", _mc("near $800 (4X)", 4), (16000, True))
check_is("MULTIPLIER: 2 K's at 2X pay $4,000", _mc("other Multiplier (2X)", 2), (4000, True))
check_is("MULTIPLIER: no readable factor stays unpriced", _mc("on Multiplier", 2), (0, False))
check_is("MULTIPLIER: a 10X wild wedge is not priced as a multiplier", _mc("10X wild", 1), (0, False))

check_is("CELEBRITY: an MDW letter flagged by walk_rounds pays $0",
         _call_money({"outcome": "hit", "letter": "S", "count": 2, "value": None,
                      "wedge": "MDW", "_celeb_mdw_zero": True}), (0, True))
check_is("...the same as a syndicated MDW letter, which is also $0",
         _call_money({"outcome": "hit", "letter": "S", "count": 2, "value": None,
                      "wedge": "MDW"}, season=40), (0, True))

print("ALL PASS" if not FAILS else "%d FAILED" % FAILS)
sys.exit(1 if FAILS else 0)
