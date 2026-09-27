#!/usr/bin/env python3
"""Tests for `landed_on` -- the wheel SPACE a spin showed.

`landed_on` is derived, and the derivation depends on `value_form`, which is the whole
reason that field is recorded. A `trailing` figure is already per letter, so it IS the
space. A `leading` or `earned` figure is the TOTAL for the call, so a call revealing n
letters was worth total/n per letter.

The version that ignored this inflated the recorded mean space from $789 to $1,250 and
put a $14,000 "space" in the data, which exists on no wheel -- and skewed NON-uniformly,
since the error grows with how many letters a call revealed.
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from build_calls import spin_info  # noqa: E402

FAILS = []


def check(name, got, want):
    if got != want:
        FAILS.append(name)
    print("  %s  %s%s" % ("PASS" if got == want else "FAIL", name,
                          "" if got == want else "   got %r want %r" % (got, want)))


def call(**kw):
    base = {"outcome": "hit", "value": None, "value_form": None, "count": 1}
    base.update(kw)
    return base


# leading / earned are TOTALS -- divide by the letters the call revealed
check("leading total over 3 letters",
      spin_info(call(value=1500, value_form="leading", count=3), "wheel"),
      (True, "$500"))
check("earned total over 2 letters",
      spin_info(call(value=900, value_form="earned", count=2), "wheel"),
      (True, "$450"))
check("a single letter needs no division",
      spin_info(call(value=900, value_form="leading", count=1), "wheel"),
      (True, "$900"))
# trailing is ALREADY the space -- dividing it would be the same bug mirrored
check("trailing is per letter already",
      spin_info(call(value=600, value_form="trailing", count=3), "wheel"),
      (True, "$600"))
check("trailing on a miss still names the space",
      spin_info(call(outcome="miss", value=3500, value_form="trailing", count=0),
                "wheel"),
      (True, "$3500"))

# A wheel space is a round number. A total that does not divide by its own letter
# count means the value or the count is wrong -- or, as in both real cases found, the
# total carries a SAME LETTER bonus on top of the letter money. Say UNKNOWN rather
# than invent a fractional space. Measured: only 3 of ~483 derived calls, and 2 of the
# 3 are self-identified SL bonus calls.
check("a total that does not divide is UNKNOWN, not a fraction",
      spin_info(call(value=2800, value_form="leading", count=3), "wheel"),
      (True, "UNKNOWN"))

# The derived space must also EXIST on that era's wheel. Divisibility alone is weak:
# on a two-letter call any even total divides. The reference is the DOCUMENTED table
# (RULES.md, from the WoF History Wiki), never the observed-value sample, which is
# biased toward notable spaces and rejected 112 correct early-season calls when tried.
check("$250 is real in S12 -- it was the wheel MINIMUM from 1996 to 1999",
      spin_info(call(value=500, value_form="leading", count=2), "wheel", 12),
      (True, "$250"))
check("...and the same $250 arrives independently via /5",
      spin_info(call(value=1250, value_form="leading", count=5), "wheel", 12),
      (True, "$250"))
check("$200 was gone by S30, so that one is UNKNOWN",
      spin_info(call(value=400, value_form="leading", count=2), "wheel", 30),
      (True, "UNKNOWN"))
check("$1,750 was never a wheel value in any era",
      spin_info(call(value=3500, value_form="leading", count=2), "wheel", 12),
      (True, "UNKNOWN"))
check("an unknown season cannot check, so it does not reject",
      spin_info(call(value=400, value_form="leading", count=2), "wheel", None),
      (True, "$200"))

# Things that are not an ordinary cash space, and must not be converted
check("a named wedge wins over any figure",
      spin_info(call(value=1500, value_form="leading", count=3, wedge="JACKPOT"),
                "wheel"),
      (True, "JACKPOT"))
check("bankrupt", spin_info(call(outcome="bankrupt"), "wheel"), (True, "BANKRUPT"))
check("lose a turn", spin_info(call(outcome="lose_a_turn"), "wheel"),
      (True, "LOSE A TURN"))
check("a spent token is no spin at all",
      spin_info(call(value=700, value_form="leading", token_used="WC"), "wheel"),
      (False, ""))
check("a speed-up has ONE spin for the round, not one per call",
      spin_info(call(value=1600, value_form="leading", count=2), "speed_up"),
      (False, ""))
check("no figure at all", spin_info(call(), "wheel"), (True, "UNKNOWN"))

# A WHEEL round that CONTAINS the speed-up (225 such rounds, S10-S38). The speed-up
# calls involved no spin, and they usually carry no value, so `phase` is the only
# thing that can say so -- without it the pipeline fabricates a spin.
check("phase speed_up in a wheel round means no spin",
      spin_info(call(phase="speed_up"), "wheel", 12, 5000),
      (False, ""))
check("a wheel-phase call in the same round still spins",
      spin_info(call(value=300, value_form="leading", count=1), "wheel", 12, 5000),
      (True, "$300"))
check("phase is authoritative even when a figure is present",
      spin_info(call(value=5000, value_form="trailing", count=2, phase="speed_up"),
                "wheel", 12, 5000),
      (False, ""))
check("fallback: a stated figure equal to the speed-up rate is a speed-up call",
      spin_info(call(value=5000, value_form="trailing", count=1), "wheel", 12, 5000),
      (False, ""))
# A MIXED round: both phases under one heading, so an unphased call is UNKNOWN rather
# than assumed either way -- the type is wrong about half the round whichever way it goes.
check("mixed round, unphased call -> spun is UNKNOWN not False",
      spin_info(call(value=300, value_form="leading", count=1), "speed_up", 12, 5000,
                mixed=True),
      (None, ""))
check("mixed round, unphased call in a WHEEL-typed round is also UNKNOWN",
      spin_info(call(value=300, value_form="leading", count=1), "wheel", 12, 5000,
                mixed=True),
      (None, ""))
check("mixed round, phase=wheel resolves it to a spin",
      spin_info(call(value=300, value_form="leading", count=1, phase="wheel"),
                "speed_up", 12, 5000, mixed=True),
      (True, "$300"))
check("mixed round, phase=speed_up resolves it to no spin",
      spin_info(call(phase="speed_up"), "wheel", 12, 5000, mixed=True),
      (False, ""))
check("a NON-mixed round is unaffected",
      spin_info(call(value=300, value_form="leading", count=1), "wheel", 12, None),
      (True, "$300"))

check("no speed_up_rate means the fallback cannot fire",
      spin_info(call(value=500, value_form="trailing", count=1), "wheel", 12, None),
      (True, "$500"))

print("\n%s\n" % ("ALL PASS" if not FAILS
                  else "%d FAILURE(S): %s" % (len(FAILS), ", ".join(FAILS))))
sys.exit(1 if FAILS else 0)
