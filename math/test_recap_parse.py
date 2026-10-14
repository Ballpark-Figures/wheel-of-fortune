"""Correctness tests for the completeness gate and the structural parser.

The two positive cases are real puzzles, 31 years apart, hand-verified against the
recaps before any code was written. The negative cases exist because a gate that
cannot fail is not a gate.

Run: python3 math/test_recap_parse.py
"""

import sys

from recap_parse import (
    answer_candidates,
    board_from_text,
    board_matches,
    find_board_blocks,
    gate,
    looks_like_board_line,
    parse_inline_penalty_box,
    parse_penalty_box,
    reveal,
    revealed_count,
    strip_trailing_filler,
    round_type,
)

FAILURES = []


def check(name, cond, detail=""):
    print(f"  {'PASS' if cond else 'FAIL'}  {name}{'  ' + detail if detail else ''}")
    if not cond:
        FAILURES.append(name)


# --- 1995-06-20, Round 1 (PHRASE) ------------------------------------------------
A95 = "PLEASE DO NOT FEED THE ANIMALS"
CALLED95 = list("RSTEHNAMOD")          # R was Angela's dud; rest are Adam's run
BOARD95 = ["_ _ E A S E", "D O / N O T / _ E E D", "T H E / A N _ M A _ S"]

# --- 2026-09-18, Mystery Round (MOVIE TITLE) -------------------------------------
A26 = "SPIDER-MAN: BRAND NEW DAY"
CALLED26 = list("TSERANMID")            # T dud (Lee); Kim's run; D (Liz) then solve
BOARD26 = ["S _ I D E R – M A N :", "_ R A N D", "N E _", "D A _"]

print("\nboard_from_text")
b95 = board_from_text(BOARD95)
check("1995 board joins", b95 == "__EASE DO NOT _EED THE AN_MA_S", repr(b95))

print("\nreveal()")
check("reveal is total", reveal("AB-C", "A") == "A_-_")

print("\ngate() — positive cases (hand-verified)")
ok, d = gate(A95, CALLED95, " ".join(BOARD95))
check("1995 PLEASE DO NOT FEED THE ANIMALS", ok, "" if ok else str(d))
ok, d = gate(A26, CALLED26, " ".join(BOARD26))
check("2026 SPIDER-MAN: BRAND NEW DAY", ok, "" if ok else str(d))

print("\ngate() — negative cases (must fail)")
ok, d = gate(A95, [c for c in CALLED95 if c != "M"], " ".join(BOARD95))
check("dropping a called letter fails", not ok,
      f"missed_calls={d.get('missed_calls')}")
check("  ...and names M as the missed call", d.get("missed_calls") == ["M"])

ok, d = gate(A95, CALLED95 + ["L"], " ".join(BOARD95))
check("inventing a call fails", not ok,
      f"phantom_calls={d.get('phantom_calls')}")
check("  ...and names L as the phantom", d.get("phantom_calls") == ["L"])

ok, _ = gate("A DIFFERENT ANSWER ENTIRELY", CALLED95, " ".join(BOARD95))
check("wrong answer fails", not ok)

print("\nround_type()")
for label, want in [
    ("Round 1", "wheel"), ("Mystery Round", "wheel"), ("PP/Express Round", "wheel"),
    ("Speed-Up", "speed_up"), ("Fortune Frenzy", "toss_up"),
    ("Triple Toss-Up", "toss_up"), ("$1,000 Toss-Up", "toss_up"),
    ("Bonus Round", "bonus"), ("$100K Bonus Round", "bonus"),
]:
    got = round_type(label)
    check(f"{label!r} -> {want}", got == want, "" if got == want else f"got {got}")

print("\nparse_penalty_box()")
grid = [
    ["PENALTY BOX", "DUDS", "LaTs", "BANKRUPTS", "DQs"],
    ["Round 1", "A (Ariel), R (Johnny)", "", "3 (Johnny, Tammy 2x)", ""],
    ["Round 2", "N (Ariel), C (Johnny)", "Tammy", "Tammy", ""],
]
pb = parse_penalty_box(grid)
check("rounds found", sorted(pb) == ["Round 1", "Round 2"])
check("duds parsed", pb["Round 1"]["duds"] == [("A", "Ariel"), ("R", "Johnny")],
      str(pb["Round 1"]["duds"]))
check("non-dud column kept", pb["Round 2"]["lats"] == ["Tammy"])
check("non-penalty table rejected", parse_penalty_box([["Round 1", "x"]]) is None)

print("\nfind_board_blocks()")
text = "Round 1: PHRASE\n\n" + "\n".join(BOARD95) + "\n\nAdam solved it for $1,650."
blocks = find_board_blocks(text)
check("one block found", len(blocks) == 1, str(blocks))
check("prose excluded", all("solved" not in b for b in blocks))

print("\nboard_matches() - the board constrains the answer")
for _b, _c, _want in [
    ("___E _AT_", "BIKE PATH", True),
    ("___E _AT_", "BIKE LANE", False),      # revealed letters must line up
    ("___E _AT_", "BIKEPATHS", False),      # length must line up
    # The board carries 16 letters, so the answer is the SINGULAR "STAR". The
    # recap prose wrote "THE STAR(s) OF THE SHOW"; the board is what settles it.
    ("T__ __A_ OF __E S___", "THE STAR OF THE SHOW", True),
    ("T__ __A_ OF __E S___", "THE STARS OF THE SHOW", False),
    (" ".join(BOARD95), A95, True),
    (" ".join(BOARD26), A26, True),
]:
    _got = board_matches(_b, _c)
    check(f"{_b[:22]!r} vs {_c[:24]!r}", _got == _want,
          "" if _got == _want else f"got {_got}")

print("\nanswer_candidates + board_matches - punctuation that used to truncate")
for _name, _prose, _board, _want in [
    # each of these was reported by extraction agents as an answer the matcher
    # could not find, though the prose stated it outright
    ("fill-in-the-blank", "He solves ? PASTRY ? KISS ? ACCENT ? GUIANA for $3,000",
     "_ _ASTR_ _ _ISS _ A__ENT _ __IANA", True),
    ("same-letter commas", "He solves BOATS, BEACHES, BARS, & BALLADS for $10,700",
     "B_ATS, BEA__ES, BARS, & BA__ADS", True),
    ("colon", "She IDs SPIDER-MAN: BRAND NEW DAY here",
     "S_IDER-MAN: _RAND NE_ DA_", True),
    ("apostrophe", "solved DISNEY'S CLASSIC ANIMATED FILMS",
     "DISNEY'S C_ASSIC ANIMA_ED _I_MS", True),
    # the matcher must still REJECT a wrong answer, or widening it bought nothing
    ("negative control", "She solves SOMETHING ELSE ENTIRELY now",
     "TOM H_N_S __NS SECON_ OSC_R", False),
]:
    _hits = [c for c in answer_candidates(_prose, [_board])
             if board_matches(_board, c)]
    check("%s -> %s" % (_name, "found" if _want else "rejected"),
          bool(_hits) == _want, repr(_hits[0][:38]) if _hits else "")

# --- a leading single-letter word, which Andy wedges a parenthetical into ----------
# "I (may) NEED MORE BANDWIDTH" is the answer I NEED MORE BANDWIDTH. Both caps-run
# patterns need four characters, so the bare "I" was never a run and the answer came
# out one letter short of its 21-cell board. Measured on two real recaps.
_lead_body = ("Depending on how the rest of this season goes, I (may) NEED MORE "
              "BANDWIDTH; for now, Frank's spinning first.")
check("leading I rejoined across a parenthetical",
      "I NEED MORE BANDWIDTH" in answer_candidates(_lead_body, []))
check("leading I actually matches its board",
      board_matches("I _EED __RE _AND__DT_", "I NEED MORE BANDWIDTH"))
check("the bare run is still offered too",
      "NEED MORE BANDWIDTH" in answer_candidates(_lead_body, []))
# A contestant's WRONG guess, introduced by a miss verb, is never a candidate. Each case is
# a real recap a census1 reader caught carrying the guess as the round's answer.
check("a missed guess is not a candidate",
      answer_candidates("Fawn misses w/ GETTING WARPED UP and we have a Triple Stumper", []) == [])
check("a blown guess is dropped and the real solve kept",
      answer_candidates("he blows the $6,100 solve by one letter with EMMY-WINNING SERIES "
                        "“THE FEAR”, as Brenda solves EMMY-WINNING SERIES "
                        "“THE BEAR” for", [])[:1] == ["THE BEAR"])
check("the cue stops at the first w/, so the next solver's answer survives",
      "ARCHAEOLOGIST" in answer_candidates(
          "Stella blows it w/ ARCHITECT, while Josh is two for two w/ ARCHAEOLOGIST.", []))
check("'the right answer of' is NOT a miss cue",
      "PIZZA PARLOR" in answer_candidates("He says the right answer of PIZZA PARLOR at the buzzer", []))
# It must not manufacture a prefix where the prose shows none.
check("no prefix invented",
      not any(c.startswith("I ") for c in
              answer_candidates("she will NEED MORE BANDWIDTH today", [])))


# --- how STRONG a board match is ---------------------------------------------------
# A prose candidate is checkable against a board only because the revealed letters pin
# it down. A board revealing nothing constrains LENGTH alone, and on a three-cell bonus
# board that let "K UK" and "W-EE-." into the corpus as answers. Measured against the
# independent Angelfire transcription: 2 of 2 zero-reveal answers wrong, vs 1-3% for
# boards showing anything.
check("blank board reveals nothing", revealed_count("___") == 0)
check("blank board still 'matches' on length alone",
      board_matches("___", "ZOO") and board_matches("___", "GUY"))
check("revealed counted, separators not", revealed_count("_E_R __G") == 3)
check("digits count as revealed", revealed_count("_5_") == 1)
check("empty board", revealed_count("") == 0 and revealed_count(None) == 0)


# --- a board line holding ONE cell -------------------------------------------------
# FILL IN THE BLANK prints its blank word as a lone "?" between two spaced-out lines.
# looks_like_board_line rejects that (too short, too few tokens), so the board was
# TRUNCATED at it: episode 50522 printed `H A R R I E T / ? / S T O W E` and the
# corpus carried the answer as "HARRIET", which then falsely convicted the S, O and W
# hits as calls on letters not in the answer.
check("FILL IN THE BLANK board keeps its ? cell",
      find_board_blocks("H A R R I E T\n\n?\n\nS T O W E\n") == ["HARRIET ? STOWE"],
      repr(find_board_blocks("H A R R I E T\n\n?\n\nS T O W E\n")))
# A lone cell must also be able to OPEN a board, or a one-letter first word is lost
# and the board comes out a cell short -- the off-by-one class all over again.
check("a leading one-cell word opens the board",
      find_board_blocks("_\n\nG O O D\n\nV _ B E\n") == ["_ GOOD V_BE"],
      repr(find_board_blocks("_\n\nG O O D\n\nV _ B E\n")))
# ...but only with a real board line following it.
check("a stray ? in prose opens nothing",
      find_board_blocks("Some prose here.\n\n?\n\nMore prose.\n") == [])
check("a trailing ? with no board opens nothing",
      find_board_blocks("?\n\nprose follows\n") == [])
# Only ? and _ count. A lone LETTER line merged boards that were correctly separate
# and cost 66 answers corpus-wide, so it is deliberately not accepted.
check("a lone letter does not join two boards",
      find_board_blocks("F R U I T\n\nX\n\nC U P\n") != ["FRUIT X CUP"],
      repr(find_board_blocks("F R U I T\n\nX\n\nC U P\n")))


# --- appended nostalgia puzzles, which belong to no round -------------------------
# Andy tacks a "Puzzle of the Week" or a dated "Classic Bonus Puzzle" onto the end of a
# round's write-up. The harvester read them as the round's own answer: 105 rounds got a
# spurious SECOND answer, and 34 more had the filler as their ONLY answer, which is
# simply wrong data. An agent handed two answers can match calls against the wrong one.
_filler = ("Ryan: $15,850 Classic Bonus Puzzle (2000): THING MDHA gave this woman... "
           "_ A N D L E _ _ _ _ She didn't get CANDLEWICK.")
check("classic bonus puzzle is stripped",
      "CANDLEWICK" not in strip_trailing_filler(_filler),
      repr(strip_trailing_filler(_filler)[-40:]))
check("...and the round's own text survives",
      "Ryan: $15,850" in strip_trailing_filler(_filler))
check("puzzle of the week is stripped",
      strip_trailing_filler("Round text. Puzzle of the Week: STREAM YOUR SHOWS")
      == "Round text. ")
# A bare "BLAST FROM THE PAST for $4,900" is a segment actually PLAYED in some eras,
# so it must NOT be stripped -- only the trailing, unplayed forms are.
check("a played Blast From The Past segment is kept",
      "BLAST FROM THE PAST for $4,900" in
      strip_trailing_filler("Jean solves BLAST FROM THE PAST for $4,900 tonight"))
check("nothing to strip leaves the body alone",
      strip_trailing_filler("ordinary round prose") == "ordinary round prose")

# A MISTYPED LOWERCASE CELL must not lose its board line. ep66852's $2K Toss-Up prints
# DEEP-SEA DIVER as two lines and the first reads `_ _ _ p - _ _ A`, so the whole line
# failed an uppercase-only test and the round kept only `D _ V E _`. That half carries
# the reveal level a toss-up buzz is measured at.
#
# The negative controls are why the rule is PER-TOKEN rather than a wider character
# class: measured over all 142,567 lines that pass the single-token test, widening the
# class outright gains the real board AND admits these two ledger lines.
# THE INLINE PENALTY BOX. 68.1% of episodes print this ledger and nothing read it, so the
# independent miss oracle covered 31% of the corpus and was documented as a SOURCE limit.
# The negative controls carry most of the weight here: a WRONG dud fails a CORRECT
# extraction, which is worse than a missing one.
def _pb(body):
    return parse_inline_penalty_box([{"label": "R1", "body": body}])

check("a DUDS line yields letter/player pairs",
      _pb("DUDS: N (Steve), I (Tammy)")
      == {"R1": {"duds": [("N", "Steve"), ("I", "Tammy")]}})
# `Y, R (both by M & H)` is TWO duds. Requiring each letter to own its parens dropped the Y.
check("letters sharing one parenthesis are several duds",
      _pb("DUDS: Y, R (both by M & H)")
      == {"R1": {"duds": [("Y", "M & H"), ("R", "M & H")]}})
# A qualifier in the parens wrecked first_name -- one dud was attributed to a player "h".
check("a qualifier is stripped from the player",
      _pb("DUDS: E (Hollie before S-U), S (Annie in S-U)")
      == {"R1": {"duds": [("E", "Hollie"), ("S", "Annie")]}})
# NEGATIVE CONTROLS.
check("a LaTs COUNT is not a dud letter",
      _pb("LaTs: 2 (Steve)") == {"R1": {"lats": ["2 (Steve)"]}})
check("a DQ description's letter is not a dud",
      _pb("SOLE DQ: Lizanne's T repeat") == {"R1": {"dqs": ["Lizanne's T repeat"]}})
check("BANKRUPT TRASH is a money line, not a ledger", _pb("BANKRUPT TRASH: $4,300") is None)
# The case-sensitivity trap: a loose LaTs? matches the Lat of these three real contestants,
# which manufactured 5,820 phantom ledger lines on the first attempt.
check("a contestant named Lateefah/Latisha/Latanya is not a ledger head",
      _pb("Lateefah: $2,700 T trio") is None
      and _pb("Latisha: T for turnover") is None
      and _pb("Latanya: $600 T, four E's") is None)

check("a lowercase cell keeps its board line",
      find_board_blocks("_ _ _ p \u2013 _ _ A\nD _ V E _\nMarcus buzzes in.")
      == ["___p\u2013__A D_VE_"])
check("a ledger line with a lowercase WORD is not a board",
      not looks_like_board_line("M & A girls: N")
      and not looks_like_board_line("M & A boys: P"))


# Headings census1 n22 readers found swallowed (2026-10-14).
import recap_parse as _rp
_sr = lambda t: [(r["label"], r["type"]) for r in _rp.split_rounds(t)]
check("a stray colon in 'Round: 2: PHRASE' still splits",
      _sr("Round 1: X\n\nfoo\n\nRound: 2: PHRASE\n\nbar")[-1] == ("Round: 2", "wheel"))
check("a slash-joined wedge prefix '$10K/Puzzler Round' splits as a wheel round",
      _sr("Round 1: X\n\nfoo\n\n$10K/Puzzler Round: THE 60's\n\nbar")[-1]
      == ("$10K/Puzzler Round", "wheel"))
check("a bare 'Puzzler' heading stays the mini-puzzle",
      _sr("Round 1: X\n\nfoo\n\nPuzzler: THING\n\nbar")[-1] == ("Puzzler", "puzzler"))

check("a stray plural in 'Rounds 2: X' still splits",
      _sr("Round 1: X\n\nfoo\n\nRounds 2: BEFORE & AFTER\n\nbar")[-1] == ("Rounds 2", "wheel"))

check("an underscore in '$1K Toss_Up' still splits as a toss-up (census1 n26, ep1564)",
      _sr("Round 1: X\n\nfoo\n\n$1K Toss_Up: LIVING THING\n\nbar")[-1]
      == ("$1K Toss_Up", "toss_up"))

_pb = lambda body: _rp.parse_inline_penalty_box([{"label": "R1", "body": body}])
check("'L, N (Tonya and Johnny, respectively)' pairs each letter with its own player",
      _pb("DUDS: L, N (Tonya and Johnny, respectively)")["R1"]["duds"]
      == [("L", "Tonya"), ("N", "Johnny")])
check("a 'respectively' whose name count does not match is dropped, not guessed",
      _pb("DUDS: L, N, S (Tonya and Johnny, respectively)") is None)
check("a shared parenthesis without 'respectively' still means one player",
      _pb("DUDS: Y, R (both by Mike)")["R1"]["duds"] == [("Y", "Mike"), ("R", "Mike")])

def _mixed(body):
    r = {"type": "speed_up", "body": body}
    _rp.mark_mixed_phases([r])
    return bool(r.get("wheel_phase"))
check("a '$1K N pair' before the speed-up rate is a wheel phase (census1, ep31348)",
      _mixed("Stuart's first moves are a $1K N pair, but then the BANKRUPT...\n"
             "...w/ the remaining consonants worth $6K a pop. Consonants were worth $6K"))
check("counted letters before the rate are a wheel phase (ep50457)",
      _mixed("Adam's off to a fast start w/ three T's, followed by two H's...\n"
             "the consonants were worth $5K each!"))
check("'said an automatic dud of N' is a wheel phase (ep57418)",
      _mixed("After Michael said an automatic dud of N, the consonants in S-U mode "
             "were worth the $250 minimum."))
check("the host's own Bankrupt still opens a PURE speed-up",
      not _mixed("After Pat's BANKRUPT near $500, the consonants were worth $900 each."))

print(f"\n{'ALL PASS' if not FAILURES else str(len(FAILURES)) + ' FAILURE(S): ' + ', '.join(FAILURES)}\n")

sys.exit(1 if FAILURES else 0)
