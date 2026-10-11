#!/usr/bin/env python3
# Consolidate extraction output into ONE analysable dataset, with a verification
# status stamped on each round BY THE GATES rather than taken from the agent.
#
# This exists because `ordering` is the extractor's self-assessment, and self-assessment
# was optimistic: rounds claiming "exact" while the board contradicted them were
# indistinguishable from sound ones. The status below is computed, never claimed.
#
#   verified_exact    complete sequence, and applying the calls to the answer
#                     reproduces the printed board exactly. Independently confirmed.
#   unverified_exact  claimed complete and nothing contradicts it, but the recap
#                     printed no usable board, so there is nothing to confirm it with.
#   verified_gapped   correctly ordered, with a KNOWN hole marked in place.
#   contradicted      claims complete and the board disagrees. Do not use for
#                     sequence analysis; kept so the rate stays visible.
#   abandoned         the extractor declined (crossword word-set, no answer).
#
# Analysis that needs exact ordering should filter to verified_exact, optionally
# plus unverified_exact. Miss-rate work can additionally use verified_gapped, since
# a marked hole does not bias which letters were recorded either side of it.
#
# Usage:
#     python3 math/build_calls.py --runs <dir> [<dir> ...] --out <csv>

import argparse
import collections
import csv
import glob
import json
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import validate_extraction as V  # noqa: E402

COLS = ["air_date", "season", "episode_id", "round_label", "round_type",
        # WHERE THE ROUND ITSELF CAME FROM -- a THIRD verdict, orthogonal to the two
        # below, exactly as `money_status` is orthogonal to `verification`.
        #
        #   structure  the splitter produced this round, so its answer, boards and
        #              category are independent of whatever the extractor said.
        #   recovered  the splitter ABSORBED it into a neighbour and only the extractor
        #              ever saw it. The calls are real -- that is why they are here
        #              rather than discarded, as they were until 2026-10-01 -- but the
        #              round's answer and boards come from the extractor TOO, so every
        #              gate it passes is self-consistent rather than independently
        #              checked. Treat it like `money_status: derived`: admissible for
        #              coverage, not evidence on its own.
        #
        # A figure going on screen should restrict to `structure`.
        "round_source",
        "ordering", "verification", "money_status", "seq", "player", "player_as_written",
        "letter", "value",
        # WHAT THE CALL ACTUALLY CONTRIBUTED, and where that came from.
        #
        # `value` is the TRANSCRIBED figure and is null whenever the recap wrote none --
        # 1,851 of 5,350 scoring hits, a third of them. But the pipeline KNOWS most of
        # those: 1,056 are speed-up calls priced by the round's rate, and hundreds more
        # carry a wedge whose value is settled (Wild Card $500/letter, Mystery face
        # $1,000, Express $1,000, MDW $0, Free Play $500 a consonant). All of that lived
        # only INSIDE the validator and never reached this file -- so anything reading
        # `calls.csv` saw a blank where the money was known, and the pipeline was
        # effectively deciding what the analysis was allowed to see.
        #
        # `value_applied` is the number the money check actually used. `value_source`
        # says which authority supplied it, so a consumer can hold its own bar:
        #   stated     -- transcribed from the recap (the strongest)
        #   rate       -- the round's speed-up per-consonant figure
        #   wedge      -- a settled value from the RULES join
        #   derived    -- solved from the round's stated total (spec RULE 2b)
        #   free       -- structurally zero (a free vowel, a token that pays nothing)
        #   unknown    -- genuinely not available; `value_applied` is blank
        "value_applied", "value_source",
        "value_form", "count", "outcome", "wedge", "wedge_type", "token_used",
        "spun", "landed_on", "speed_up_rate", "penalty_waived", "inferred",
        # THE DECISION STATE: what the board looked like when this call was made.
        #
        # This is the whole point of the corpus and it was missing. A miss recorded as
        # "Austin called C and it was not there" says nothing about strategy; the question
        # is what the player KNEW when they chose. These four columns are that:
        #
        #   board_before   the puzzle with every letter called BEFORE this call revealed,
        #                  unrevealed cells as `_`, spaces kept
        #   reveal_n       revealed letter cells before this call
        #   reveal_total   letter cells in the answer (so n/total is the reveal fraction)
        #   called_before  every letter already called this round, in order, `|`-joined
        #
        # NOTHING IS EXTRACTED FOR THIS. The board before a call is a pure function of the
        # answer and the calls that preceded it, so it is computed wherever an answer
        # exists -- 84.1% of calls. An earlier gap audit looked for a `board_before` field
        # on the extracted rounds, found none and reported 0 of 813, which flatly
        # contradicted the 71.3% the sufficiency audit measured: the data was never
        # missing, the column and the function were.
        "board_before", "reveal_n", "reveal_total", "called_before",
        "answer", "url"]

# Calls that involve NO spin of the wheel.
#   a vowel is bought out of money already won
#   a solve attempt is not a spin
#   a speed-up round has ONE final spin for the whole round, not one per call
#   an Express run continues without spinning after the first landing
NO_SPIN_OUTCOMES = {"buy_vowel_hit", "solve", "wrong_solve", "gap"}

# Agents transcribe the wedge verbatim, which is right -- it keeps WHICH trip was on
# the wheel, and you cannot value a prize you did not record. But verbatim does not
# GROUP: "DICK'S GIFT TAG" and "GIFT TAG" are the same kind of thing, and one agent
# normalised gift tags while keeping trips verbatim, then flagged its own
# inconsistency. So canonicalise into a TYPE here and keep the verbatim alongside.
WEDGE_TYPES = [
    ("TOP_DOLLAR",           (r"^TD\b", r"TOP DOLLAR")),
    ("MILLION_DOLLAR_WEDGE", (r"^MDW\b", r"MILLION",)),
    ("MYSTERY_WEDGE",        (r"^MW\b", r"MYSTERY")),
    ("WILD_CARD",            (r"^WC\b", r"WILD CARD")),
    ("FREE_PLAY",            (r"FREE PLAY",)),
    ("FREE_SPIN",            (r"^FS\b", r"FREE SPIN")),
    ("JACKPOT",              (r"JACKPOT",)),
    ("EXPRESS",              (r"EXPRESS",)),
    ("DOUBLE_PLAY",          (r"DOUBLE PLAY", r"^DP\b")),
    ("SAME_LETTER_BONUS",    (r"^SL\b",)),
    ("XL",                   (r"^XL\b",)),
    ("GIFT_TAG",             (r"GIFT TAG",)),
    ("SURPRISE",             (r"SURPRISE",)),
]


def wedge_type(w):
    """Canonical category for a transcribed wedge; anything unmatched is a PRIZE."""
    w = (w or "").strip().upper()
    if not w:
        return ""
    for name, pats in WEDGE_TYPES:
        for pat in pats:
            if re.search(pat, w):
                return name
    return "PRIZE"


_SPACES = None


def wheel_spaces(season):
    """Cash values that era's wheel DOCUMENTEDLY carried, or None if unknown.

    The `documented` table only -- transcribed from the WoF History Wiki via
    RULES.md. The `observed` block in the same file is a biased sample and must not
    be used here; `build_wheel_spaces.py` explains why.
    """
    global _SPACES
    if _SPACES is None:
        path = pathlib.Path(__file__).resolve().parent / "data" / "shared" / \
            "wheel_spaces.json"
        _SPACES = json.loads(path.read_text()) if path.exists() else {}
    try:
        s = int(season)
    except (TypeError, ValueError):
        return None
    for era in _SPACES.get("documented", []):
        lo, hi = era["seasons"]
        if lo <= s <= hi:
            return set(era["spaces"])
    return None


def spin_info(call, round_type, season=None, speed_up_rate=None, mixed=False):
    """(spun, landed_on) -- what the wheel showed for this call.

    `landed_on` is the single uniform answer to "what was on that spin": a cash
    amount, a wedge name, or a penalty. It is DERIVED from the transcribed fields
    rather than separately recorded, so it needs no re-extraction; `value` and
    `wedge` remain the raw transcription underneath it.
    """
    out = call.get("outcome")
    if out in NO_SPIN_OUTCOMES:
        return False, ""
    if (call.get("token_used") or "").strip():
        return False, ""          # a token spend uses no spin
    phase = (call.get("phase") or "").strip().lower().replace("-", "_")
    # `phase` OVERRIDES the round's type in both directions, because a two-phase round
    # exists under BOTH types and each type gets it wrong for one half:
    #   * a WHEEL round containing the speed-up  -- 247 rounds; unmarked, its speed-up
    #     calls are priced as spins, INVENTING a space the wheel never showed
    #   * a SPEED_UP round containing the wheel phase first -- 79 rounds, found by an
    #     extraction agent; unmarked, its wheel calls are treated as spinless, LOSING
    #     a real spin that the prose states outright ("$300 T", "landed on $10K")
    # The second is the mirror of the first and was missed when `phase` was added.
    # So the spec requires BOTH phases marked explicitly in a two-phase round.
    #
    # Absent `phase`, the round type still decides, which keeps every single-phase
    # round byte-identical and means a missing mark can only cost a value, never
    # fabricate one.
    if phase in ("speed_up", "su"):
        return False, ""
    # A MIXED round holds both phases (878 of them; `wheel_phase`+`speed_up_phase` in
    # the structure). Without `phase` on the call the round type decides, and for a
    # mixed round the type is wrong about half the calls whichever way it points --
    # inventing a spin in a wheel-typed one, discarding a real spin in a speed_up-typed
    # one. Neither is acceptable, so say UNKNOWN rather than pick. `spun` is None here,
    # which the writer emits as an empty cell and the coverage figures exclude.
    if mixed and not phase:
        return None, ""
    if phase != "wheel" and round_type == "speed_up":
        return False, ""          # one final spin for the round, not per call
    # A WHEEL round can CONTAIN the speed-up, because the same puzzle ran out of time
    # and was finished in speed-up mode -- the recapper writes both phases under one
    # heading ("The board for S-U mode..."), so the parser correctly produces one
    # round typed `wheel`. Measured: 225 such rounds, every season S10-S38.
    #
    # Those speed-up calls involved NO spin, so pricing them as one would invent a
    # space the wheel never showed -- the same class of error as the leading/trailing
    # confusion above, and worse, because it fabricates a spin rather than mis-scaling
    # one. The round's own stated `speed_up_rate` identifies them: a call paying
    # exactly that rate per letter is a speed-up call.
    #
    # Deliberately one-sided. A wheel-phase call that happens to be worth exactly the
    # speed-up rate is suppressed too, which loses a landed_on we could have had. That
    # is the safe direction: a missing value is honest, an invented spin is not.
    # `phase` is handled above and is AUTHORITATIVE. Nothing else in the schema can
    # recover it: these calls usually carry NO value at all (the rate lives on the
    # round), so they are indistinguishable from an unpriced wheel call by their fields.
    #
    # Fallback for a round where `phase` was not set but a call states a figure equal
    # to the round's speed-up rate. One-sided on purpose: it can only SUPPRESS a
    # landed_on, never invent one, so a wheel call coincidentally worth the rate costs
    # us a value rather than fabricating a spin.
    if speed_up_rate:
        per_letter = call.get("value")
        n = call.get("count")
        if (per_letter is not None and call.get("value_form") in ("leading", "earned")
                and isinstance(n, int) and n > 1 and per_letter % n == 0):
            per_letter = per_letter // n
        if per_letter == speed_up_rate:
            return False, ""
    if out == "bankrupt":
        return True, "BANKRUPT"
    if out == "lose_a_turn":
        return True, "LOSE A TURN"
    wedge = (call.get("wedge") or "").strip().upper()
    if wedge:
        return True, wedge_type(wedge)   # group by TYPE; verbatim kept in `wedge`
    v = call.get("value")
    if v is not None:
        # `landed_on` is the SPACE, so the figure has to be converted to one, and the
        # conversion depends on `value_form` -- which is the whole reason that field
        # is recorded. A `trailing` figure is already per letter, i.e. the space. A
        # `leading` or `earned` figure is the TOTAL for the call, so a call that
        # revealed n letters was worth total/n per letter.
        #
        # Getting this wrong is not cosmetic: it inflated the recorded mean space from
        # $789 to $1,250 and put a $14,000 "space" in the data, which exists on no
        # wheel. It also skews NON-uniformly, since the error scales with how many
        # letters a call revealed, so good calls look like they landed on bigger money.
        #
        # The division is corroborated against spins the recaps state DIRECTLY in
        # trailing notation: every derived value is a multiple of 50, and 97.1% of
        # them are values that independently occur as a stated space.
        n = call.get("count")
        if (call.get("value_form") in ("leading", "earned")
                and isinstance(n, int) and n > 1):
            if v % n:
                # A wheel space is a round number, so a total that does not divide by
                # its own letter count means the value or the count is wrong. Say
                # UNKNOWN rather than invent a fractional space.
                return True, "UNKNOWN"
            space = v // n
            # DIVISIBILITY IS WEAK EVIDENCE ON ITS OWN -- on a two-letter call ANY
            # even total divides -- so the result is also checked against the values
            # that era's wheel documentedly carried. Measured: 477 of 480 derived
            # spaces match (99.4%).
            #
            # An earlier version of this check used values OBSERVED in the prose and
            # had to be reverted: that sample is biased toward notable spaces and
            # rejected 112 correct early-season calls. The documented table has no
            # such problem, and it also settled the $250 question -- $250 was the
            # wheel MINIMUM from 1996 to 1999, so the 21 early-season calls deriving
            # to it are right, and RULE 1's leading-is-a-total convention holds in
            # every era. The arithmetic had already implied as much: $500/2, $750/3,
            # $1000/4 and $1250/5 all give the same $250.
            known = wheel_spaces(season)
            if known and space not in known:
                return True, "UNKNOWN"
            return True, "$%d" % space
        return True, "$%s" % v
    return True, "UNKNOWN"


def canonical_players(results_for_episode):
    """{spelling seen: one canonical spelling} for a single EPISODE.

    The recapper's own prose changes its mind about a name between rounds -- ep 156949
    writes `Mark` in Round 1 and the Jackpot Round and `Marc` in the Mystery Round and
    Round 4. An agent transcribing faithfully therefore produces TWO identities for one
    player, which is correct transcription and wrong data: anything joining on the
    player (who missed most, who held a token, whose money moved) counts them as two
    people.

    So identity is settled HERE, once per episode, instead of being asked of the agent.
    The variant test is `validate_extraction._spelling_variant`, which accepts only a
    doubled letter added or dropped, or a substitution between letters spelling the same
    sound. It was checked against all 6,284 episodes: 20 merges, every one plainly one
    person, with real opponents such as Marc/Mary and Jim/Kim left distinct.

    The MOST FREQUENT spelling wins, ties going to the alphabetically first, so the
    choice is deterministic across runs. The raw transcription is kept in
    `player_as_written`, so nothing is lost and every merge is auditable.
    """
    counts = collections.Counter()
    for r in results_for_episode:
        for rnd in r.get("rounds") or []:
            for c in rnd.get("calls") or []:
                who = (c.get("player") or "").strip()
                if who:
                    counts[who] += 1
    canon = {}
    for name in sorted(counts, key=lambda n: (-counts[n], n)):
        for chosen in dict.fromkeys(canon.values()):
            if V._spelling_variant(V.first_name(name), V.first_name(chosen)):
                canon[name] = chosen
                break
        else:
            canon[name] = name
    return canon


# A LETTER MULTIPLIER written as a parenthetical on the call. The Words-With-Friends
# crossword weeks put double- and triple-letter bonuses on the board, and the recapper
# marks them inline: `$850 C (DL)`, `$850 G (TL)`. They are REAL money -- confirmed exactly
# by the round's own arithmetic in ep174156 (S44): Tony's `$850 C (DL)` + `$1K P pair` +
# `$700 D` reconciles to the stated $3,400 only as 850x2, and Lucy's `$850 G (TL)` solve
# closes at $2,550 only as 850x3.
#
# Left undetected they make the money wrong by 2x or 3x on those calls WHILE the round
# still reports `verified_exact`, because that tier certifies letters and ordering and says
# nothing about money. That combination -- wrong and marked trustworthy -- is the one
# outcome worth engineering against, so an UNRECOGNISED modifier is treated as
# money-destroying rather than ignored.
_MULT = {"DL": 2, "TL": 3}
_MOD_RE = re.compile(r"\$[\d,]+K?\s+[A-Z]\s*\(([A-Za-z0-9 '/&-]{1,14})\)")


def round_multipliers(prose):
    """({multiplier token: factor} found on this round's calls, ...) -- see the note above.

    A DENY-list of known multipliers, NOT an allow-list of benign tokens, and the corpus
    settles which is right. Surveying every short parenthetical that follows a letter call
    gives 35 distinct tokens over 743 occurrences, of which `DL` and `TL` appear exactly
    ONCE each; all the rest is commentary, and it is open-ended -- `NMC` 425, `CLOSE CALL`
    143, `COMPLETE BOARD` 101, then a tail including `WOW`, `ODDLY ENOUGH` and
    `PAM STUTTERED`. No allow-list can be complete against that, and an earlier attempt at
    one false-positived on all 10 `NMC` rounds in the trials.

    So an unrecognised parenthetical is treated as COMMENTARY, and the safety net is the
    money rather than the token list: a multiplier we failed to apply necessarily makes the
    round fail G7, which is already reported as `unreconciled` and already filtered out. A
    token list cannot be made exhaustive; the arithmetic needs no vocabulary.

    The residual risk, stated plainly: a NEW multiplier appearing in a round G7 cannot
    examine (46% of rounds print no comparable total) would pass unnoticed. That is an
    argument for G7 coverage, not for guessing at tokens.
    """
    found = {}
    for m in _MOD_RE.finditer(prose or ""):
        tok = m.group(1).strip().upper()
        if tok in _MULT:
            found[tok] = _MULT[tok]
    return found


def applied_value(c, er, rnd, season=None):
    """(the money this call contributed, which authority supplied it).

    ONE function, called from the row builder, so `calls.csv` reports exactly what the
    money check used. Before this the two could differ silently: the file showed the
    transcribed figure while `_g7` priced the call from the wedge join or the speed-up
    rate, so a consumer reading the file saw a blank where the pipeline knew the number.

    Order matters and mirrors `_call_money`: a transcribed figure beats everything, then a
    derivation, then the wedge join, then the round's rate.
    """
    rate = V._num(er.get("speed_up_rate"))
    # THE AMOUNT COMES FROM THE VALIDATOR, always. A first version reimplemented the
    # pricing here and immediately drifted: it returned `unknown` for a bought vowel,
    # which `_call_money` has always priced at -$250 (or $0 under Free Play), so 2,429
    # calls looked unvalued when the pipeline knew them exactly. One source of truth.
    amt, ok = V._call_money(c, rate, season, rnd.get("prose"))
    if not ok:
        return "", "unknown"
    # Only the SOURCE is decided here, and it mirrors `_call_money`'s own precedence.
    if c.get("value") is not None:
        return amt, "stated"
    if c.get("value_derived") is not None:
        return amt, "derived"
    _, wedge_ok = V.wedge_cash(c.get("wedge"), c.get("count"), season,
                               rnd.get("prose"), c.get("letter"))
    if wedge_ok:
        return amt, "wedge"
    if rate and c.get("outcome") == "hit" and not (c.get("wedge") or "").strip():
        return amt, "rate"
    # Everything left is structural: a bought vowel's $250, a vowel miss, and every
    # outcome that scores nothing in any era.
    return amt, "rule"


def money_status(rnd, er, season=None):
    """How much do we trust this round's MONEY -- a separate question from its letters.

    `verification` certifies the board and the turn structure. It has never said anything
    about money, and G7 examines under half of all rounds, so "the letters are right and the
    money is unverified" was not sayable. It is the true state of most rounds.
    """
    if round_multipliers(rnd.get("prose")):
        # A letter multiplier the money path does not yet apply, so this round's money is
        # wrong by that factor. 2 rounds corpus-wide (one S44 week); flagged, not guessed.
        return "known_wrong"
    notes = []
    g7 = V._g7(rnd, er, notes, season=season)
    if g7 is None:
        return "not_checked"
    if not g7:
        return "unreconciled"
    # DERIVED, not EXACT. When a call carries `value_derived` (spec RULE 2b), the missing
    # figure was solved FROM the stated total, so the round reconciles by construction and
    # calling it independently verified would be circular. It still beats `not_checked` --
    # the value is forced, admissible and its arithmetic was recomputed here -- so it gets
    # a tier of its own between the two, and a consumer wanting only externally-confirmed
    # money can filter on `exact` alone.
    # A worked-out prize worth or a gap's worked-out money is the same kind of value
    # (spec "WORKED-OUT VALUES", 2026-10-11), so `has_derived` covers all three.
    if V.has_derived(er, season):
        return "derived"
    return "exact"


def reveal_state(answer, prior_letters):
    """(board_before, reveal_n, reveal_total) given the letters called before a call.

    A letter cell is any alphanumeric position; spaces, hyphens and punctuation are kept
    as themselves because they are visible on the board from the start and are not
    something a player reveals. `reveal_total` therefore counts only the cells that CAN be
    revealed, so `reveal_n / reveal_total` is the fraction of the puzzle the player could
    see.

    RSTLNE IS NOT PRE-REVEALED in a wheel round -- that is the bonus round -- so a round
    starts fully blank and every revealed cell traces to a call in this list.
    """
    if not answer:
        return "", "", ""
    up = str(answer).upper()
    have = {str(x).upper() for x in prior_letters if x}
    out, n, total = [], 0, 0
    for ch in up:
        if ch.isalnum():
            total += 1
            if ch in have:
                out.append(ch)
                n += 1
            else:
                out.append("_")
        else:
            out.append(ch)
    return "".join(out), n, total


def classify(rnd, er, carried=frozenset()):
    if er.get("unclear"):
        return "abandoned", None, None
    g1, g2, _ = V.validate_round(rnd, er, carried)
    if (g1 is False) or (g2 is False):
        return "contradicted", g1, g2
    if (er.get("ordering") or "exact") == "gapped":
        return "verified_gapped", g1, g2
    if g1 is None:
        return "unverified_exact", g1, g2
    return "verified_exact", g1, g2


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", nargs="+", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    rows = []
    stat = collections.Counter()
    mstat_count = collections.Counter()
    seen = set()

    for run in args.runs:
        run = pathlib.Path(run)
        tasks = {}
        for f in glob.glob(str(run / "tasks" / "task_*.json")):
            t = json.loads(pathlib.Path(f).read_text(encoding="utf-8"))
            tasks[t["episode_id"]] = t
        # PRE-PASS: settle player identity per episode across every shard that touched
        # it, before any row is written. Done here rather than inside the loop below so
        # a name appearing in only one shard still resolves against the others.
        by_episode = collections.defaultdict(list)
        for f in sorted(glob.glob(str(run / "results" / "*_task_*.json"))):
            by_episode[json.loads(pathlib.Path(f).read_text(encoding="utf-8")
                                  ).get("episode_id")].append(f)
        canon_by_episode = {}
        for eid_, files in by_episode.items():
            canon_by_episode[eid_] = canonical_players(
                [json.loads(pathlib.Path(x).read_text(encoding="utf-8")) for x in files])
        for f in sorted(glob.glob(str(run / "results" / "*_task_*.json"))):
            r = json.loads(pathlib.Path(f).read_text(encoding="utf-8"))
            eid = r.get("episode_id")
            canon = canon_by_episode.get(eid, {})
            t = tasks.get(eid)
            if not t:
                continue
            for rnd, er, carried in V.walk_rounds(t, r):
                if not rnd:
                    continue
                key = (eid, er.get("label"))
                if key in seen:          # a duplicated shard; keep the first
                    continue
                seen.add(key)
                status, _, _ = classify(rnd, er, carried)
                stat[status] += 1
                mstat = money_status(rnd, er, season=V._num(t.get("season")))
                mstat_count[mstat] += 1
                answer = rnd.get("known_answer") or rnd.get("carried_answer") or ""
                rtype = rnd.get("type")
                # Letters revealed so far THIS ROUND, in call order. A round can hold
                # several puzzles (a Triple Toss-Up), but this loop walks one `calls` list
                # against one answer, which is the wheel/speed-up case the column is for.
                _prior = []
                for i, c in enumerate(er.get("calls") or []):
                    _board, _rn, _rt = reveal_state(answer, _prior)
                    _called_before = "|".join(_prior)
                    # A letter counts as revealed only if it HIT. A miss reveals nothing,
                    # which is exactly why the state before the next call still shows it
                    # absent -- and a repeat call of a letter already up is why `repeat`
                    # exists as an outcome.
                    if c.get("letter") and c.get("outcome") in (
                            "hit", "buy_vowel_hit"):
                        _prior.append(str(c["letter"]).upper())
                    spun, landed = spin_info(
                        c, rtype, t.get("season"), er.get("speed_up_rate"),
                        # The TASK round carries `holds_both_phases`; `wheel_phase` and
                        # `speed_up_phase` live on the STRUCTURE round and are never
                        # exported, so reading them here made `mixed` always False and the
                        # mixed branch of spin_info dead code in production. Verified: zero
                        # task rounds in any trial carry `wheel_phase`.
                        mixed=bool(rnd.get("holds_both_phases")))
                    inf = c.get("inferred") or []
                    if not isinstance(inf, list):
                        inf = [inf]
                    _applied = applied_value(c, er, rnd, t.get("season"))
                    rows.append({
                        "air_date": t.get("air_date") or "",
                        "season": t.get("season") or "",
                        "episode_id": eid,
                        "round_label": er.get("label"),
                        "round_type": rnd.get("type"),
                        "round_source": ("recovered" if rnd.get("_recovered")
                                         else "structure"),
                        "ordering": er.get("ordering") or "",
                        "verification": status,
                        "money_status": mstat,
                        "seq": i,
                        "player": canon.get((c.get("player") or "").strip(),
                                            c.get("player") or ""),
                        "player_as_written": c.get("player") or "",
                        "letter": c.get("letter") or "",
                        "value": "" if c.get("value") is None else c["value"],
                        "value_applied": _applied[0],
                        "value_source": _applied[1],
                        "value_form": c.get("value_form") or "",
                        "count": c.get("count", ""),
                        "outcome": c.get("outcome"),
                        "wedge": (c.get("wedge") or "").upper(),
                        "wedge_type": wedge_type(c.get("wedge")),
                        "token_used": (c.get("token_used") or "").upper(),
                        "spun": spun,
                        "landed_on": landed,
                        # round-level: the per-consonant rate a speed-up states once
                        "speed_up_rate": er.get("speed_up_rate") or "",
                        "penalty_waived": bool(c.get("penalty_waived")),
                        "inferred": "|".join(inf),
                        "board_before": _board,
                        "reveal_n": _rn,
                        "reveal_total": _rt,
                        "called_before": _called_before,
                        "answer": answer,
                        "url": t.get("url") or "",
                    })

    # REFUSE a silent zero. This globs `*_task_*.json` while validate_extraction globs
    # `*.json`, so a result file named any other way is INVISIBLE here and visible there --
    # and the only symptom was "calls written 0", which reads like an empty run rather than
    # a naming mismatch. It cost a whole regression batch before an extraction agent
    # spotted the two conventions disagreeing. A run that produced results but no rows is
    # now an error, not a quiet success.
    if not rows:
        stray = []
        for run in args.runs:
            rd = pathlib.Path(run) / "results"
            if not rd.is_dir():
                continue
            stray += [q.name for q in sorted(rd.glob("*.json"))
                      if "_task_" not in q.name and not q.name.startswith("_")]
        msg = ("build_calls matched NO calls. This script reads "
               "results/*_task_*.json (the EXTRACTION_SPEC convention).")
        if stray:
            msg += ("\n  %d result file(s) present but NOT matching that pattern: %s"
                    % (len(stray), ", ".join(stray[:6])))
            msg += "\n  Rename them to <agent>_task_<episode_id>.json and re-run."
        raise SystemExit(msg)

    out = pathlib.Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=COLS)
        w.writeheader()
        w.writerows(rows)

    spun_rows = [r for r in rows if r["spun"] is True]
    unknown_spun = [r for r in rows if r["spun"] is None]
    known = [r for r in spun_rows if r["landed_on"] != "UNKNOWN"]
    # Report the conversion, because `landed_on` is now a DERIVED space rather than a
    # transcribed figure and a reader should be able to see how often that mattered.
    derived = [r for r in spun_rows
               if r["value_form"] in ("leading", "earned") and not r["wedge"]
               and isinstance(r["count"], int) and r["count"] > 1]
    if spun_rows:
        print("  of which %d (%.1f%%) are a per-call TOTAL converted to the space by "
              "dividing by the letter count" % (len(derived),
                                                100.0 * len(derived) / len(spun_rows)))
    print("spin coverage: %d calls involved a spin, %d of them have a known"
          " landed_on (%.1f%%)"
          % (len(spun_rows), len(known),
             100 * len(known) / max(len(spun_rows), 1)))
    if unknown_spun:
        print("  plus %d calls in a MIXED wheel/speed-up round carrying no `phase`, so "
              "whether they spun is\n  unknown rather than assumed -- mark `phase` in "
              "extraction to resolve them (gate G10)" % len(unknown_spun))
    print()
    n = sum(stat.values())
    print("rounds consolidated  %d" % n)
    for k in ("verified_exact", "unverified_exact", "verified_gapped",
              "contradicted", "abandoned"):
        print("  %-18s %4d  %5.1f%%" % (k, stat[k], 100 * stat[k] / max(n, 1)))
    usable = stat["verified_exact"] + stat["unverified_exact"]
    print("\n  exact ordering (verified + unverified)  %.1f%%" % (100 * usable / max(n, 1)))
    print("  usable incl. gapped                     %.1f%%"
          % (100 * (usable + stat["verified_gapped"]) / max(n, 1)))
    # MONEY is a separate question from letters, and reported separately so the two can
    # never be conflated again. `verified_exact` above certifies the board and the turn
    # order; it has never said anything about whether the money is right.
    mn = sum(mstat_count.values())
    if mn:
        print("\nmoney_status (INDEPENDENT of the tiers above):")
        for k, why in (("exact", "reconciles against the recap's own total"),
                       ("derived", "a missing figure was SOLVED from the stated total "
                                   "and its arithmetic recomputed -- forced, not checked"),
                       ("unreconciled", "G7 examined it and it does NOT add up"),
                       ("not_checked", "G7 could not examine it"),
                       ("known_wrong", "a letter multiplier we do not apply -- EXCLUDE")):
            print("  %-14s %4d  %5.1f%%   %s"
                  % (k, mstat_count[k], 100 * mstat_count[k] / mn, why))
        bad = mstat_count["known_wrong"] + mstat_count["unreconciled"]
        print("  -> %d round(s) must be filtered out of any analysis "
              "(see wheel-of-fortune/CLAUDE.md)" % bad)
    print("\ncalls written %d -> %s" % (len(rows), out))


if __name__ == "__main__":
    sys.exit(main())
