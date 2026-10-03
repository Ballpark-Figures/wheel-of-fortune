#!/usr/bin/env python3
"""Is every rule we price with actually CONFIRMED, and in which ERAS?

"The rules held" and "the rules are covered" are different claims. A trial where no shard
contradicts a rule says nothing about the rule's reach: SAME LETTER held in every trial for
weeks, because every observation came from S38+, and then failed at S28. This report exists
so readiness is a measurement rather than a judgement.

ONE ROW PER RULE, carrying five things:

  CANDIDATES   rounds in the corpus where the rule COULD apply, from a raw-prose (or label)
               detector. This is the measure of how COMMON the rule is.
  EXERCISED    extracted rounds that actually invoke it.
  DISCRIM      of those, how many are DISCRIMINATING -- the arithmetic EXCLUDES the competing
               reading, rather than merely being consistent with ours. A round that closes
               under both readings is evidence for neither.
  ERAS         the seasons the discriminating evidence spans, set against the rule's own
               stated boundaries.
  VERDICT      CONFIRMED / THIN / ERA-SKEWED / UNTESTED / NO DETECTOR.

THREE DESIGN RULES, each of which was learned by getting it wrong:

1. **A DETECTOR MUST NOT SHARE VOCABULARY WITH THE PRICING IT CHECKS.** These detectors read
   RAW PROSE and never call `normalize_wedge`. If they did, a notation the normaliser misses
   would be invisible to the detector AND the pricing -- the same blind spot twice, which is
   how `suspect_headers` inherited `_ROUND_RE`'s failures verbatim.

2. **A ROUND-TYPE rule keys on the LABEL, a MECHANIC rule on the PROSE, and confusing them
   costs an order of magnitude.** MEASURED: `Triple Toss-Up` appears in 1,349 round LABELS
   (S37-S44) and 81 BODIES. A body-only detector reports 39 and looks plausible.

3. **KNOWN POSITIVES ARE HARVESTED FROM THE EXTRACTIONS, NOT FROM THE DETECTOR.** A positive
   taken from the detector's own output proves nothing -- it is circular. So for each rule the
   gate asks: of the rounds where an AGENT recorded this mechanic, how many does the PROSE
   detector find? Those are two independent axes, and a detector that misses agent-confirmed
   rounds is reported BROKEN and its zero is refused. This is the instruction that matters
   most: `arms.json` failed exactly here, and three shards independently reported that every
   one of their "category bonus stated" episodes carried no category bonus at all.

LOOSE vs STRICT, because coverage and SELECTION want opposite things. The candidate count
wants RECALL (how common is the mechanic). Picking trial episodes wants PRECISION (this round
really does exercise it) -- and an over-generous selector is precisely what made `arms.json`
useless. So each rule carries both, and the selector uses `strict`.

    python3 math/check.py rule-coverage
"""
import argparse
import collections
import contextlib
import json
import pathlib
import re
import sys

BASE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE))
import validate_extraction as V  # noqa: E402
import recap_parse as rp  # noqa: E402

STRUCT = BASE / "data" / "local" / "andynwof" / "structure.ndjson"
RUNS = BASE / "data" / "local" / "extraction"

# A rule needs this many DISCRIMINATING cases, on both sides of every stated boundary,
# before it is CONFIRMED. Three is the project's standing bar for "not thin".
DISCRIM_MIN = 3
# A mechanic firing in fewer than this many rounds corpus-wide is PARKED as RARE rather
# than chased: the night's effort goes where the corpus actually is.
COMMON_FLOOR = 20


class Rule:
    """One rule, its detector, and what would confirm it."""

    def __init__(self, key, heading, where, loose, strict=None, family=None,
                 boundaries=(), wedges=(), exercise=None, episode_filter=None,
                 note=""):
        self.key = key
        self.heading = heading
        self.where = where              # "prose" | "label"
        # THREE TIERS, each with a job the others cannot do:
        #   strict  SELECTION. Picking a trial episode wants PRECISION -- an over-generous
        #           selector is exactly what made arms.json useless.
        #   loose   the CANDIDATE COUNT. Wants RECALL: how common is this mechanic.
        #   family  GATE CLASSIFICATION ONLY, and deliberately WIDER than loose. When an
        #           agent records the mechanic and `loose` missed the round, `family` says
        #           whether the prose mentions the mechanic AT ALL. It separates a
        #           detector I can fix from a round no prose detector can ever see.
        self.loose = re.compile(loose, re.I) if loose else None
        self.strict = re.compile(strict or loose, re.I) if (strict or loose) else None
        self.family = re.compile(family, re.I) if family else self.loose
        self.boundaries = tuple(boundaries)
        # The wedge names an AGENT would record for this mechanic. Used ONLY to count
        # EXERCISED and to drive the gate -- never by the detector.
        self.wedges = tuple(w.upper() for w in wedges)
        # For a rule that is not a wedge at all (a floor, a bonus, a round type), a
        # predicate over the EXTRACTED round saying whether it invokes the rule.
        self.exercise = exercise
        # SOME RULES ARE EPISODE-LEVEL AND NO ROUND PATTERN CAN SEE THEM. A team week is
        # named by its STANDINGS ROSTER, not by any phrase in a round -- so a regex that
        # tries is the arms.json failure all over again. Mine was: `the [A-Z][a-z]+s`
        # matched "the vowels" and `&` matched "Spa & Salon Wish gift tag", so three SOLO
        # episodes were selected as team weeks and a shard had to tell me. A predicate over
        # the episode's STRUCTURE rounds is the honest instrument.
        self.episode_filter = episode_filter
        self.note = note

    def text(self, rnd):
        return (rnd.get("label") if self.where == "label" else rnd.get("body")) or ""

    def detects(self, rnd, strict=False):
        rx = self.strict if strict else self.loose
        return bool(rx and rx.search(self.text(rnd)))


# ---------------------------------------------------------------------------
# THE TABLE. `wedges` are the names agents record, harvested from the corpus of
# results; the detector never sees them.
# ---------------------------------------------------------------------------
RULES = [
    Rule("gift_tag", "GIFT TAG -- flat $1,000 pre-S30; $1,000 + count x $500 from S30",
         # `hayneedle.com gift an M` and `Beef Bucks credit card` are both real.
         "prose", r"gift tag|gift ?card|gift certificate|credit card|\bgift\b|\bGT\b|\bGC\b",
         strict=r"gift tag|gift ?card|gift certificate",
         family=r"\btag\b|\bcard\b|certificate|spree|\bgift\b", boundaries=(30,),
         wedges=("GIFT TAG",)),
    Rule("wild_card", "WILD CARD -- $0/letter before S30, $500/letter from S30",
         "prose", r"\bWild Card\b|\bWC\b", strict=r"\bWild Card\b|\bWC\b",
         boundaries=(30,), wedges=("WC", "WILD CARD")),
    Rule("jackpot_letter", "THE JACKPOT LETTER -- $0 before S24, $500/letter from S24",
         "prose", r"\bJackpot\b|\bJP\b", strict=r"\bJackpot\b", boundaries=(24,),
         wedges=("JACKPOT",)),
    Rule("mystery_face", "MYSTERY WEDGE face -- $500 before S22, $1,000 from S22",
         "prose", r"\bMystery Wedge\b|\bMW\b", strict=r"\bMystery Wedge\b|\bMW\b",
         boundaries=(22,), wedges=("MW", "MYSTERY")),
    Rule("mw_flip", "A WON MYSTERY-WEDGE FLIP PAYS $10,000 FLAT (a PRIZE before S23)",
         # The recapper's flip vocabulary is RISK and DECLINE far more often than
         # "flip": `risked her`, `before he risk`, `before she declines`.
         "prose", r"\bflip|flips it|turns it over|gambl|\brisk|declin",
         strict=r"\bflip|gambl|\brisk(?:s|ed|ing)?\b|declin",
         boundaries=(23,), wedges=("MW", "MYSTERY")),
    Rule("free_play", "FREE PLAY -- $500 a consonant, $0 a vowel",
         "prose", r"\bFree Play\b|\bFP\b", strict=r"\bFree Play\b",
         wedges=("FREE PLAY",)),
    Rule("free_spin", "FREE SPIN -- $0/letter before S25, refused from S25, revived S42",
         "prose", r"\bFree Spin\b|\bFS\b", strict=r"\bFree Spin\b",
         boundaries=(25, 42), wedges=("FREE SPIN", "FS")),
    Rule("ten_k", "THE $10,000 WEDGE -- $10,000 FLAT, and it outlived its recorded death",
         "prose", r"\$10K\b|\$10,000 wedge", strict=r"\$10K\b", wedges=("$10K", "10K")),
    Rule("express", "EXPRESS -- $1,000 per consonant, and a MISS IS A BANKRUPT",
         "prose", r"\bEXPRESS\b", strict=r"\bEXPRESS\b", wedges=("EXPRESS",)),
    Rule("top_dollar", "TOP DOLLAR by ROUND POSITION",
         "prose", r"\bTop Dollar\b|\bTD\b", strict=r"\bTop Dollar\b|\bTD\b",
         wedges=("TD", "TOP DOLLAR")),
    Rule("prize_wedge", "THE PRIZE / TRIP WEDGE pays per-letter cash from ~S29",
         "prose", r"PRIZE ON THE WHEEL|prize wedge|\btrip\b",
         strict=r"PRIZE ON THE WHEEL|prize wedge", boundaries=(29,),
         wedges=("PRIZE",)),
    Rule("half_car", "THE 1/2 CAR PLATE sits on a $500 space",
         # `1⁄2-CAR` uses the FRACTION SLASH U+2044, and `1/2 KIA` names the brand
         # instead of the word CAR -- two spellings an ASCII `1/2 CAR` cannot reach.
         "prose", r"1[/⁄½]\s*2?\s*-?\s*[A-Z]{2,}|½|half car|1/2",
         strict=r"1[/⁄]2\s*-?\s*[A-Z]{2,}|½\s*[A-Z]{2,}",
         wedges=("1/2 CAR", "HALF CAR")),
    Rule("same_letter", "SAME LETTER -- category from S28, flat $1,000 bonus from S32",
         # STRICT TARGETS ONLY THE NOTATIONS THAT CAN DISCRIMINATE, which a shard worked out
         # and which matters more than it sounds. Form 1 -- `the SL Bonus of five C's for
         # $5K` -- states a TOTAL that already contains the bonus, so the arithmetic is
         # byte-identical whether or not the rule exists and the round can NEVER confirm it.
         # Only form 2 (`the SL bonus of three $700 B's`, a per-letter rate) and form 3
         # (`for $1,800 + $1K`, the bonus stated beside the figure) can.
         # MEASURED over S32+: 149 rounds use form 1, 84 use form 2 and 6 use form 3, with
         # 71 fresh episodes carrying a discriminating one. A selector keyed on SAME LETTER
         # generally would have spent a trial on rounds that cannot settle anything.
         "prose", r"\bSAME LETTER\b|\bSL\b",
         strict=r"\b(?:SL|SAME LETTER)\b[^.\n]{0,40}?\$[\d,]+K?\s+[A-Z]'s"
                r"|\b(?:SL|SAME LETTER)\b[^.\n]{0,60}?\+\s*\$[\d,]+K?",
         boundaries=(28, 32), wedges=()),
    Rule("surprise", "SURPRISE awards a PRIZE, not per-letter cash",
         "prose", r"\bSURPRISE\b", strict=r"\bSURPRISE\b", wedges=("SURPRISE",)),
    Rule("mdw", "THE MILLION DOLLAR WEDGE pays nothing per letter",
         "prose", r"\bMDW\b|Million Dollar Wedge", strict=r"\bMDW\b",
         wedges=("MDW",)),
    Rule("multiplier", "A MULTIPLIER WEDGE EXISTS (DL/TL) and no table had a row",
         "prose", r"\(DL\)|\(TL\)|double letter|triple letter",
         strict=r"\(DL\)|\(TL\)", wedges=("DL", "TL")),
    Rule("house_floor", "THE HOUSE MINIMUM -- a solve is topped up to a floor",
         # `for a $150 bonus` IS the top-up, which RULES.md documents outright ("THE
         # HOUSE-MINIMUM TOP-UP IS OFTEN WRITTEN `a $N bonus`, AND THE FIGURE IS THE
         # DELTA"). A detector keyed only on "minimum" misses every round that uses it.
         "prose", r"house minimum|\bminimum\b|for an? \$[\d,]+ bonus",
         strict=r"house minimum|\bminimum\b|for an? \$[\d,]+ bonus",
         boundaries=(23,), wedges=()),
    Rule("floor_vs_prize", "THE FLOOR DOES NOT REACH A SOLVE THAT DELIVERS A PRIZE",
         "prose", r"house minimum|\bminimum\b", strict=r"house minimum",
         wedges=()),
    Rule("team_floor", "$2,000 IS THE TEAM FLOOR -- $1,000 per contestant, FROM S23",
         # STRICT asks only for a floor; TEAM-NESS comes from `episode_filter`, because it
         # is a property of the EPISODE's roster and no round pattern can see it. The
         # version this replaces tried, and matched "the vowels" and "Spa & Salon Wish".
         "prose", r"\$2,000 minimum|\bteam\b|couples|family",
         strict=r"minimum|for an? \$[\d,]+ bonus",
         episode_filter=lambda rounds: rp.is_team_episode(rounds),
         boundaries=(23,), wedges=()),
    Rule("category_bonus", "THE CATEGORY BONUS -- a real mechanic with an ERA SERIES",
         # `a surprise question on what show`, and `the $2K bonus for saying Place` -- the
         # figure-first form, which is how the recapper usually writes a paid one.
         "prose", r"bonus (?:question|answer)|surprise question|\$[\d,]+K? bonus",
         strict=r"bonus (?:question|answer)|surprise question|\$[\d,]+K? bonus", boundaries=(13, 14, 16, 24),
         wedges=()),
    Rule("triple_sweep", "A TRIPLE TOSS-UP SWEEP pays $10,000 FROM S39; 3 x $2,000 before",
         "label", r"Triple Toss-?\s?Up", strict=r"Triple Toss-?\s?Up",
         boundaries=(39,), wedges=()),
    Rule("puzzler", "THE PUZZLER -- a second puzzle, flat $3,000 in S16-S23",
         "prose", r"\bPUZZLER\b", strict=r"\bPUZZLER\b", wedges=()),
    Rule("jackpot_pot", "THE JACKPOT MUST BE SOLVED IMMEDIATELY or the pot is forfeit",
         "prose", r"\bpot\b", strict=r"\$[\d,]+K?\s*pot", wedges=("JACKPOT",)),
    Rule("vowel_cost", "A VOWEL COSTS $250, free in a speed-up and on FREE PLAY",
         # The recapper often writes the CHARGE rather than the word -- `-$250`, or a bare
         # `two A's` inside a run -- so the purchase vocabulary alone under-detects.
         "prose", r"buys?\b|vowel|-\$250|\(\s*-\$", strict=r"\bbuys\b|-\$250", wedges=()),
    Rule("count_form", "THE `$N (count X's)` FORM IS PER LETTER",
         "prose", r"\$[\d,]+K?\s*\(\s*\w+\s+[A-Z]'s", strict=r"\$[\d,]+K?\s*\(\s*\w+\s+[A-Z]'s",
         wedges=()),
    Rule("prize_folding", "PRIZE FOLDING -- the standings fold a worth from S21",
         "prose", r"worth \$[\d,]+", strict=r"worth \$[\d,]+", boundaries=(21,),
         wedges=()),
    Rule("wc_bonus_consonant", "A WILD CARD carried into the BONUS ROUND buys a 4th consonant",
         "prose", r"\bWild Card\b|\bWC\b", strict=r"\bWC\b.*bonus|bonus.*\bWC\b",
         wedges=("WC",)),
    Rule("speed_up_rate", "THE SPEED-UP RATE -- the final spin plus the bonus",
         # A round whose TYPE is already speed_up needs no "final spin" phrase; only a
         # wheel round converting mid-way announces it. Keying on the phrase alone
         # reported 60 phantom gaps, every one an ordinary Speed-Up.
         "prose", r"Final Spin|final spin|per consonant|[Ss]peed-?\s?[Uu]p",
         strict=r"[Ff]inal [Ss]pin|per consonant",
         wedges=()),
]


# GATE FAMILIES, attached after the table rather than inline, so each pattern sits in one
# place and a new rule cannot silently inherit its neighbour's. DELIBERATELY WIDER than each
# rule's `loose`: the family's only job is to say whether the prose mentions the mechanic AT
# ALL, which separates a detector I can fix from a round no prose detector can ever see.
FAMILY = {
    "wild_card":          r"wild ?card|\bWC\b",
    "jackpot_letter":     r"jackpot|\bJP\b|\bpot\b",
    "mystery_face":       r"mystery|\bMW\b|\bMDW\b|wedge",
    "mw_flip":            r"flip|gamble|turns? it over|mystery|\bMW\b",
    "free_play":          r"free ?play|\bFP\b|\bfree\b",
    "free_spin":          r"free ?spin|\bFS\b|token|\bfree\b",
    "ten_k":              r"\$10K|\$10,000|ten thousand",
    "express":            r"express|\bXP\b",
    "top_dollar":         r"top ?dollar|\bTD\b",
    "prize_wedge":        r"prize|trip|\bcar\b|spree|worth \$",
    "half_car":           r"1/2|\u00bd|half|\bcar\b|plate",
    "same_letter":        r"same ?letter|\bSL\b|sponsor",
    "surprise":           r"surprise",
    "mdw":                r"\bMDW\b|million",
    "multiplier":         r"\(DL\)|\(TL\)|double|triple|multiplier",
    "jackpot_pot":        r"\bpot\b|jackpot",
    "wc_bonus_consonant": r"wild ?card|\bWC\b|consonant",
    "house_floor":        r"minimum|floor|bonus",
    "floor_vs_prize":     r"minimum|floor|prize|trip",
    "team_floor":         r"minimum|team|couple|family",
    "category_bonus":     r"bonus|question|answer",
    "triple_sweep":       r"triple|sweep|toss",
    "puzzler":            r"puzzler|second puzzle",
    "vowel_cost":         r"vowel|buy|\bbuys\b",
    "count_form":         r"\$[\d,]+K?\s*\(",
    "prize_folding":      r"worth \$|cash ?&|cash and",
    "speed_up_rate":      r"final spin|per consonant|speed",
}
for _r in RULES:
    if _r.key in FAMILY:
        _r.family = re.compile(FAMILY[_r.key], re.I)


# WHAT COUNTS AS EXERCISING THE RULE, read off the EXTRACTION. A wedge NAME is the right
# signal for a wedge rule, but it is wrong for everything else -- and getting that wrong
# is not a harmless undercount, it INVENTS detector gaps. MEASURED: scoring every
# Mystery-Wedge round as exercising the FLIP rule produced 333 phantom detector misses,
# because most MW rounds never flip. A flip is a FIELD, not a wedge.
def _calls(er):
    return er.get("calls") or []


def _flip(er):
    return any((c.get("flip") or "") in ("won", "lost", "declined") for c in _calls(er))


def _wheelish(er):
    """A wheel or speed-up round -- never a toss-up or bonus round."""
    t = (er.get("type") or "").strip().lower()
    if t:
        return t in ("wheel", "speed_up")
    # No type recorded: a bonus round is the one that names bonus in its label.
    return "bonus" not in (er.get("label") or "").lower()


def _priced_prize(er):
    """A prize WON, whose worth the page states -- the only kind a folding rule can test.

    `state` IS REQUIRED HERE, and leaving it out was a bug a shard caught: an `offered`
    prize -- announced on the wheel, never landed on -- carries a `figure`, so a round that
    won nothing counted as exercising `prize_folding` and `prize_wedge`. Nothing folds when
    nothing was won. A legacy row with no `state` is still accepted, since the field is new
    and most existing results predate it.
    """
    if V._num(er.get("prize_figure")):
        return True
    for p in (er.get("prizes") or []):
        if not isinstance(p, dict) or not V._num(p.get("figure")):
            continue
        if p.get("state") in (None, "won"):
            return True
    return False


def _kind(er, kind):
    return any(e.get("kind") == kind for e in (er.get("stated_totals") or []))


# Rules whose EXERCISE the extraction cannot pin, so the count is a proxy and a gap
# computed from it is noise rather than a finding.
WEAK_EXERCISE = {"count_form"}

EXERCISE = {
    "mw_flip":            _flip,
    "jackpot_pot":        lambda er: _kind(er, "jackpot_pot"),
    "house_floor":        lambda er: er.get("floor_topup") is not None,
    # WHEEL ROUNDS ONLY. A bonus round carries prize fields and is not a prize wedge,
    # and not scoping these invented 199 and 148 phantom detector gaps respectively --
    # every one of them a `$100K Bonus Round`.
    # A WORTH IS REQUIRED, not merely a prize. A trip the page never prices cannot
    # exercise a rule about whether a WORTH folds, and counting it did -- which produced
    # 56 and 35 "detector gaps" that were really rounds with nothing to fold.
    "floor_vs_prize":     lambda er: _wheelish(er) and _priced_prize(er),
    "category_bonus":     lambda er: isinstance(er.get("category_bonus"), dict),
    "puzzler":            lambda er: bool(er.get("second_puzzle")),
    "speed_up_rate":      lambda er: er.get("speed_up_rate") is not None,
    "count_form":         lambda er: any(c.get("value_form") == "trailing"
                                         for c in _calls(er)),
    "vowel_cost":         lambda er: any(c.get("outcome") == "buy_vowel_hit"
                                         for c in _calls(er)),
    "prize_folding":      lambda er: _wheelish(er) and _priced_prize(er),
    "prize_wedge":        lambda er: _wheelish(er) and (
                                     bool(er.get("prizes")) or er.get("prize_figure")),
    # THE KEY'S PRESENCE, not a non-None value. The spec now requires `sl_bonus: 0` on a
    # pre-S32 SAME LETTER round precisely so this predicate can see it; testing for a
    # truthy value would miss the entire no-bonus era again.
    "same_letter":        lambda er: any("sl_bonus" in c for c in _calls(er)),
    "triple_sweep":       lambda er: len(er.get("puzzles") or []) >= 3,
    # READS `wild_card_pick`, NOT A CALL. A bonus round's `calls` is `[]` by schema, so the
    # previous predicate -- a token_used on a call -- could never fire. A shard measured it:
    # ZERO hits across all 736 bonus rounds ever extracted, while 58 of them carry
    # `wild_card_pick`. The rule would have read UNTESTED forever.
    "wc_bonus_consonant": lambda er: bool(er.get("wild_card_pick")) or
                                     len(er.get("picks") or []) >= 5,
    "multiplier":         lambda er: any(c.get("multiplier") for c in _calls(er)),
    "team_floor":         lambda er: er.get("floor_topup") is not None,
}
for _r in RULES:
    if _r.key in EXERCISE:
        _r.exercise = EXERCISE[_r.key]


# THE COMPETING READING. A round is DISCRIMINATING only if the arithmetic closes under the
# rule's value and FAILS under the alternative -- a round that closes under both is evidence
# for neither, and counting those is how a rule reads settled on nothing.
#
# THE ALTERNATIVE IS FORCED BY PATCHING `wedge_cash` ITSELF, NOT `_WEDGE_CASH`.
#
# The first version patched the table, and it SILENTLY MEASURED THE WRONG THING. Several
# rules are implemented as explicit era branches that return BEFORE any table lookup --
# `if key == "GIFT TAG" and season < 30: return 1000, True` is one, and 10K, 10K PLATE and
# FREE SPIN are others. Patching the table cannot reach those, so both readings priced
# identically and every pre-S30 gift-tag round came back NOT DISCRIMINATING. The report then
# said `gift_tag ... discrim eras S30-S40`, which reads exactly like the era skew this
# report exists to find -- while four shards had reported dollar-exact pre-S30 cases that
# same day. A measurement is only evidence of what it actually measured.
#
# Each entry is (matcher, price(count) -> dollars). The matcher is either a key as
# `normalize_wedge` SPELLS IT, or a callable over the RAW wedge string for a mechanic the
# normaliser does not recognise at all.
#
# A WRONG KEY HERE IS SILENT AND LOOKS LIKE A FINDING, which is why `_check_alt_keys` below
# refuses to let one pass. Two of the twelve were wrong on the first writing: `TD`, because
# `normalize_wedge("TD")` returns "TOP DOLLAR", and `1/2 CAR`, which it does not recognise at
# all -- it returns None for `1/2 CAR` (282 calls), `1/2 KIA` (30) and `1/2-CAR` (2). Both
# forced NOTHING, so both rules reported zero discriminating cases, and `top_dollar` read as
# the table's one UNTESTED rule on the strength of a typo.
def _is_half_car(raw):
    u = (raw or "").upper().replace("\u2044", "/")
    return "1/2" in u or "\u00bd" in u


ALT = {
    "gift_tag":       ("GIFT TAG",    lambda n: 500 * (n or 1)),
    "wild_card":      ("WC",          lambda n: 0),
    "jackpot_letter": ("JACKPOT",     lambda n: 0),
    "mystery_face":   ("MYSTERY",     lambda n: 500 * (n or 1)),
    "ten_k":          ("10K",         lambda n: 10000 * (n or 1)),
    "express":        ("EXPRESS",     lambda n: 500 * (n or 1)),
    "half_car":       (_is_half_car,  lambda n: 0),
    "mdw":            ("MDW",         lambda n: 500 * (n or 1)),
    "surprise":       ("SURPRISE",    lambda n: 500 * (n or 1)),
    "free_play":      ("FREE PLAY",   lambda n: 0),
    "free_spin":      ("FREE SPIN",   lambda n: 500 * (n or 1)),
    "top_dollar":     ("TOP DOLLAR",  lambda n: 0),
}


# A SECOND FORM OF ALTERNATIVE, for a rule that is a FIELD rather than a wedge value. The
# `_force_wedge` route can only reprice a wedge, so a rule carried by `flip` or `sl_bonus` had
# no discriminator at all and read as "no discriminator" however much evidence existed. These
# return a MODIFIED round under the competing reading; the round discriminates when it closes
# as recorded and fails as modified.
def _alt_flip_pays_face(er):
    """The competing reading for a WON flip: it pays the era FACE, not $10,000 flat."""
    out = dict(er)
    out["calls"] = [dict(c, flip="declined") if c.get("flip") == "won" else c
                    for c in er.get("calls") or []]
    return out


def _alt_sl_bonus(er):
    """The competing reading for SAME LETTER, and it RUNS BOTH WAYS by era.

    Post-S32 the rule says a $1,000 bonus applies, so the alternative REMOVES it. Pre-S32 the
    rule says there is NO bonus, so the alternative is that one applied after all -- which
    means ADDING $1,000, not stripping a field that is already absent.

    The first version only stripped, which made the pre-S32 half of the rule structurally
    untestable: on a round asserting `sl_bonus: 0` the strip is a no-op, the round closes
    identically either way, and two exact discriminating closes at S29 and S30 scored nothing
    while the table reported the rule UNTESTED. A shard diagnosed it from the source.
    """
    out = dict(er)
    calls = []
    for c in er.get("calls") or []:
        if "sl_bonus" not in c:
            calls.append(c)
        elif V._num(c.get("sl_bonus")):
            calls.append({k: v for k, v in c.items() if k != "sl_bonus"})
        else:
            calls.append(dict(c, sl_bonus=1000))      # pre-S32: suppose it HAD applied
    out["calls"] = calls
    return out


ALT_ROUND = {
    "mw_flip":     _alt_flip_pays_face,
    "same_letter": _alt_sl_bonus,
}


def _check_alt_keys():
    """Every string matcher must survive `normalize_wedge`, or it forces nothing.

    Reported, never raised: a broken key must be visible in the output rather than kill the
    whole report, and an exception in a check is itself a finding (see check.py).
    """
    bad = []
    for rule_key, (matcher, _p) in sorted(ALT.items()):
        if callable(matcher):
            continue
        if V.normalize_wedge(matcher) != matcher:
            bad.append((rule_key, matcher, V.normalize_wedge(matcher)))
    return bad


@contextlib.contextmanager
def _force_wedge(key, price):
    """Price ONE wedge by `price(count)` through every code path in `wedge_cash`.

    Wraps the function rather than the table precisely because the era branches bypass the
    table -- see the note above.
    """
    orig = V.wedge_cash
    match = key if callable(key) else (lambda raw: V.normalize_wedge(raw) == key)

    def patched(wedge, count, *a, **kw):
        # *a/**kw ON PURPOSE. The first version mirrored `wedge_cash`'s parameters by hand,
        # and the moment that function gained a `flip` argument every patched call raised
        # TypeError -- see `_closes`. A wrapper must never restate the signature it wraps.
        if match(wedge):
            return price(count), True
        return orig(wedge, count, *a, **kw)

    V.wedge_cash = patched
    try:
        yield
    finally:
        V.wedge_cash = orig


@contextlib.contextmanager
def _no_floor():
    """Price the round as if NO house minimum existed.

    The competing reading for all three floor rules at once: a round that closes WITH the
    floor in the arithmetic and fails without it is discriminating evidence that the floor
    fired and at what value. Patches the function, not a table, for the same reason the
    wedge force does -- the floor is computed, not looked up.

    A KNOWN LIMITATION, measured rather than suspected: of 11 rounds carrying a
    `floor_topup`, 4 close as wired and ALL FOUR still close with the floor removed, because
    without it the round simply falls through to ordinary reconciliation and that also
    passes. So the floor is not load-bearing in any round we currently hold, and all three
    floor rules honestly read UNTESTED. A sharper alternative would be the floor firing at a
    DIFFERENT value -- $500 instead of $1,000, or the team $2,000 -- which is worth building
    once a trial supplies a round where the floor actually decides the arithmetic.
    """
    orig = V.house_floor
    V.house_floor = lambda *a, **k: None
    try:
        yield
    finally:
        V.house_floor = orig


ALT_CTX = {
    "house_floor": _no_floor,
    "team_floor": _no_floor,
    "floor_vs_prize": _no_floor,
}


CRASHES = []


class _Crash:
    """A G7 call that RAISED. Distinct from n/a on purpose -- see `_closes`."""

    def __repr__(self):
        return "CRASH"


CRASH = _Crash()


def _closes(rnd, er, season, team=False):
    """Does G7 reconcile this round? True / False / None for n-a / CRASH if it raised.

    CRASH IS A SEPARATE VALUE BECAUSE SWALLOWING IT TO `None` MADE A BUG READ AS EVIDENCE,
    AND THAT IS THE WORST THING THIS REPORT COULD DO.

    The first version returned `None` on any exception. `discriminates` then asked whether
    the alternative reading "is not True" -- and `None is not True`, so **every** rule came
    back DISCRIMINATING on **every** round where the call raised. A shard caught it: the
    patched wrapper's hand-written signature lost the `flip` argument the day `wedge_cash`
    gained one, so the patch raised on every call, and the report's discrimination counts
    roughly doubled overnight on nothing at all. 4 of 9 ALT cases in that shard's three
    episodes were false positives.

    So a crash is now its own value, `discriminates` refuses to score it, and the count is
    printed in the header. A report that cannot tell a crash from a finding is worse than no
    report.
    """
    try:
        return V._g7(rnd, er, [], season=season, team=team)
    except Exception as exc:
        CRASHES.append("%s %s: %s" % (rnd.get("label"), type(exc).__name__, exc))
        return CRASH


def discriminates(rule, rnd, er, season, team=False):
    """True when the round closes as wired and FAILS under the competing reading."""
    spec = ALT.get(rule.key)
    alt_round = ALT_ROUND.get(rule.key)
    alt_ctx = ALT_CTX.get(rule.key)
    if spec is None and alt_round is None and alt_ctx is None:
        return None
    if _closes(rnd, er, season, team) is not True:
        return False
    if alt_ctx is not None:
        with alt_ctx():
            alt = _closes(rnd, er, season, team)
    elif alt_round is not None:
        alt = _closes(rnd, alt_round(er), season, team)
    else:
        key, price = spec
        with _force_wedge(key, price):
            alt = _closes(rnd, er, season, team)
    # A CRASH IS NOT EVIDENCE. `None` (an honest n-a under the alternative) still counts as
    # the alternative failing, because a reading that makes the round uncheckable is a
    # reading the arithmetic does not support. A raised exception says nothing at all.
    if alt is CRASH:
        return None
    return alt is not True


def load_structure():
    """[(season, episode_id, round)] for every round in the corpus."""
    out = []
    for line in STRUCT.open(encoding="utf-8"):
        d = json.loads(line)
        s = d.get("season")
        for r in d.get("rounds") or []:
            out.append((s, str(d.get("id")), r))
    return out


def load_results(team_by_episode=None):
    """(episode_id, label) -> (extracted round, task round, season, team).

    Carries the TASK round and the episode's season and team flag, because the
    discrimination test re-prices the round and `_g7` needs all three. Pooled over every
    run, first writer wins, so an episode extracted twice contributes once.
    """
    out = {}
    for rd in sorted(RUNS.glob("*/results")):
        tasks = {}
        for tp in (rd.parent / "tasks").glob("task_*.json"):
            try:
                d = json.loads(tp.read_text(encoding="utf-8"))
            except json.JSONDecodeError:
                continue
            tasks[str(d.get("episode_id"))] = d
        for rp in rd.glob("*_task_*.json"):
            try:
                res = json.loads(rp.read_text(encoding="utf-8"))
            except json.JSONDecodeError:
                continue
            eid = str(res.get("episode_id"))
            task = tasks.get(eid)
            if task is None:
                continue
            season = V._num(task.get("season"))
            team = bool((team_by_episode or {}).get(eid))
            trounds = {r.get("label"): r for r in (task.get("rounds") or [])}
            for er in res.get("rounds") or []:
                key = (eid, er.get("label"))
                if key in out:
                    continue
                out[key] = (er, trounds.get(er.get("label")), season, team)
    return out


def agent_wedges(er):
    """Every wedge name the agent recorded on this round's calls, upper-cased."""
    got = set()
    for c in er.get("calls") or []:
        w = (c.get("wedge") or "").strip().upper()
        if w:
            got.add(w)
        t = (c.get("token_used") or "").strip().upper()
        if t:
            got.add(t)
    return got


def needs(rows):
    """Rule -> the era the next trial should target, for every rule still unconfirmed.

    For ERA-SKEWED that is the side of the boundary with NO discriminating evidence, which
    is the whole point: a rule with six confirmations all after its own boundary is exactly
    how SAME LETTER read as settled while failing at S28. For UNTESTED or THIN it is the
    thinnest-evidence era, which in this corpus is nearly always pre-S34 (~6% sampled).
    """
    out = {}
    for rule, cand, cs, exercised, es, discrim, ds, nstrict, verdict, note in rows:
        if verdict == "CONFIRMED" or verdict.startswith(("PARKED", "WEAK")):
            continue
        want = None
        if verdict.startswith("ERA-SKEWED"):
            # The missing side of each unmet boundary.
            for b in rule.boundaries:
                lo = any(x < b for x in ds)
                hi = any(x >= b for x in ds)
                if not lo:
                    want = ("before", b)
                    break
                if not hi:
                    want = ("from", b)
                    break
        if want is None:
            # The thinnest-evidence era is pre-S34 (~6% sampled) -- but ONLY where the
            # mechanic exists there. Triple Toss-Up first appears at S37, so targeting
            # "before S34" sent the selector after an empty set and the rule read as
            # uncoverable. Fall back to the mechanic's own earliest era.
            if cs and min(cs) >= 34:
                want = ("from", min(cs))
            else:
                want = ("before", 34)
        out[rule.key] = (rule, want, verdict)
    return out


def select(rows, struct, results, limit, per_rule=DISCRIM_MIN):
    """Episodes that exercise the most unconfirmed rules, greedily, newest-thinnest first.

    PRECISION MATTERS HERE AND NOWHERE ELSE: this uses each rule's `strict` detector, never
    `loose`. An over-generous selector is exactly what made arms.json useless -- three
    shards reported that every one of their "category bonus stated" episodes carried no
    category bonus at all.
    """
    need = needs(rows)
    seen_eps = {eid for eid, _lab in results}
    # episode -> the needy rules its rounds strictly exercise, in the era we want
    cover = collections.defaultdict(set)
    season_of = {}
    # Rounds grouped by episode, so an episode-level filter can be applied once.
    by_ep = collections.defaultdict(list)
    for season, eid, r in struct:
        by_ep[eid].append(r)
    ep_ok = {}
    for season, eid, r in struct:
        if eid in seen_eps or season is None:
            continue          # a FRESH episode, or the trial re-reads what we have
        season_of[eid] = season
        for key, (rule, (side, b), _v) in need.items():
            if side == "before" and not season < b:
                continue
            if side == "from" and not season >= b:
                continue
            if rule.episode_filter is not None:
                ok = ep_ok.get((key, eid))
                if ok is None:
                    try:
                        ok = bool(rule.episode_filter(by_ep[eid]))
                    except Exception:
                        ok = False
                    ep_ok[(key, eid)] = ok
                if not ok:
                    continue
            if rule.detects(r, strict=True):
                cover[eid].add(key)
    # AIM FOR `per_rule` EPISODES PER NEEDY RULE, NOT ONE. CONFIRMED requires at least
    # DISCRIM_MIN discriminating cases, and a round that exercises a rule discriminates it
    # only sometimes -- so a one-episode-per-rule selection cannot confirm anything, however
    # good its coverage looks. Greedy on the rules still short of their quota.
    picked = []
    hits = collections.Counter()
    while len(picked) < limit and cover:
        def gain_of(e):
            return sum(1 for k in cover[e] if hits[k] < per_rule)
        best = max(cover, key=lambda e: (gain_of(e), -season_of[e]))
        if gain_of(best) == 0:
            break
        new = sorted(k for k in cover[best] if hits[k] < per_rule)
        for k in cover[best]:
            hits[k] += 1
        picked.append((best, season_of[best], new))
        del cover[best]
    covered = {k for k in need if hits[k] >= 1}
    return picked, need, covered, hits


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--show", type=int, default=6,
                    help="how many broken-detector examples to print")
    ap.add_argument("--select", type=int, default=0, metavar="N",
                    help="also emit N fresh episodes that exercise the unconfirmed rules")
    args = ap.parse_args()

    struct = load_structure()
    team_by_episode = {}
    for line in STRUCT.open(encoding="utf-8"):
        d = json.loads(line)
        team_by_episode[str(d.get("id"))] = V.rp.is_team_episode(d.get("rounds"))
    results = load_results(team_by_episode)
    # episode_id -> season, so an extracted round can be placed in an era.
    season_of = {}
    rounds_by_key = {}
    for s, eid, r in struct:
        season_of[eid] = s
        rounds_by_key[(eid, r.get("label"))] = (s, r)

    print("=" * 78)
    print("RULE COVERAGE -- is each rule CONFIRMED, and in which eras?")
    print("=" * 78)
    print("  corpus rounds:        %d" % len(struct))
    print("  extracted rounds:     %d  (pooled over every run)" % len(results))
    print("  CONFIRMED needs:      >=%d discriminating cases, both sides of every boundary"
          % DISCRIM_MIN)
    print("  COMMON floor:         a mechanic in >=%d corpus rounds" % COMMON_FLOOR)
    if CRASHES:
        print("\n  !! %d G7 CALL(S) RAISED. A crash is NOT a finding and is not scored;"
              % len(CRASHES))
        print("     every one of these is a bug in this report or in the validator:")
        for c in CRASHES[:5]:
            print("       %s" % c[:88])
        if len(CRASHES) > 5:
            print("       ... and %d more" % (len(CRASHES) - 5))
    _bad = _check_alt_keys()
    if _bad:
        print("\n  !! DEAD ALT KEY(S) -- these force nothing, so their rules CANNOT")
        print("     discriminate and will read as UNTESTED for no real reason:")
        for rk, got, norm in _bad:
            print("       %-18s %r normalises to %r" % (rk, got, norm))
    print()

    rows = []
    broken = []
    for rule in RULES:
        cand = 0
        cand_seasons = set()
        strict_rounds = []
        for s, eid, r in struct:
            if rule.detects(r):
                cand += 1
                if s is not None:
                    cand_seasons.add(s)
                if rule.detects(r, strict=True):
                    strict_rounds.append((s, eid, r.get("label")))

        # EXERCISED, and the KNOWN-POSITIVE GATE on two independent axes.
        exercised = 0
        discrim = 0
        ex_seasons = set()
        dis_seasons = set()
        missed_by_detector = []
        for (eid, label), (er, task_rnd, season, team) in results.items():
            if rule.exercise is not None:
                try:
                    hit = bool(rule.exercise(er))
                except Exception:
                    hit = False
            else:
                got = agent_wedges(er)
                hit = bool(rule.wedges) and bool(got & set(rule.wedges))
            if not hit:
                continue
            exercised += 1
            s = season_of.get(eid)
            if s is not None:
                ex_seasons.add(s)
            # DISCRIMINATING: closes as wired AND fails under the competing reading. Only
            # asked of rounds that exercise the rule -- a round that never invokes it cannot
            # discriminate it.
            if task_rnd is not None:
                d = discriminates(rule, task_rnd, er, season, team)
                if d:
                    discrim += 1
                    if s is not None:
                        dis_seasons.add(s)
            # The agent says this mechanic is here. Does the PROSE detector agree?
            sr = rounds_by_key.get((eid, label))
            if sr and not rule.detects(sr[1]):
                # FIXABLE means the prose DOES mention the mechanic and my pattern is too
                # narrow -- `gift certificate` where I matched only tag/card. PROSE-SILENT
                # means the prose never names it and the agent read it off the ARITHMETIC
                # ("the residual here is exactly +$1,000"). The second is not a detector
                # bug and must never be "fixed", or the detector starts chasing agent
                # inferences instead of what the page says.
                kind = ("FIXABLE" if rule.family.search(rule.text(sr[1]))
                        else "PROSE-SILENT")
                missed_by_detector.append((eid, label, s, kind))

        if rule.key in WEAK_EXERCISE:
            # The extraction records no field that pins this rule, so `exercised` is a
            # PROXY and a detector gap computed from it means nothing. Say so rather than
            # report a number that reads like a finding. `count_form` is the clear case:
            # the rule is about the `$N (count X's)` NOTATION, and all the extraction keeps
            # is `value_form: "trailing"`, which every per-letter figure carries.
            missed_by_detector = []
        fixable = [m for m in missed_by_detector if m[3] == "FIXABLE"]
        silent = [m for m in missed_by_detector if m[3] == "PROSE-SILENT"]
        # THE VERDICT ANSWERS ONE QUESTION ONLY: is the rule CONFIRMED. A narrow detector
        # or a prose-silent round is a caveat on the CANDIDATE COUNT and must not mask it --
        # the first version put them first in the precedence, so `gift_tag`, with 235
        # discriminating cases spanning S17-S41, reported "DETECTOR GAP (6)" and read as
        # unconfirmed. Detector health is now its own column.
        note = ""
        if fixable:
            note = "detector -%d" % len(fixable)
            broken.append((rule, missed_by_detector))
        elif silent:
            note = "prose-silent %d" % len(silent)
        verdict = None
        if rule.key in WEAK_EXERCISE:
            verdict = "WEAK SIGNAL (proxy)"
        elif rule.loose is None:
            verdict = "NO DETECTOR"
        elif cand < COMMON_FLOOR:
            verdict = "PARKED (rare)"
        # THE ERA TEST. A rule with a stated boundary needs discriminating evidence on BOTH
        # sides of it, or it is ERA-SKEWED however many cases it has. This is the whole
        # reason the report exists: SAME LETTER had six confirmations and all of them after
        # its own boundary.
        unmet = [b for b in rule.boundaries
                 if not (any(x < b for x in dis_seasons) and any(x >= b for x in dis_seasons))]
        if verdict is None:
            if (ALT.get(rule.key) is None and ALT_ROUND.get(rule.key) is None
                    and ALT_CTX.get(rule.key) is None):
                verdict = "no discriminator"
            elif discrim == 0:
                verdict = "UNTESTED"
            elif discrim < DISCRIM_MIN:
                verdict = "THIN (%d)" % discrim
            elif unmet:
                verdict = "ERA-SKEWED (%s)" % ",".join("S%d" % b for b in unmet)
            else:
                verdict = "CONFIRMED"
        rows.append((rule, cand, sorted(cand_seasons), exercised, sorted(ex_seasons),
                     discrim, sorted(dis_seasons), len(strict_rounds), verdict, note))

    print("%-19s %6s %6s %6s %-11s %-21s %s"
          % ("rule", "cand", "exerc", "discr", "discrim eras", "verdict", "detector"))
    print("-" * 78)
    for rule, cand, cs, exercised, es, discrim, ds, nstrict, verdict, note in rows:
        def span(ss):
            return "S%d-S%d" % (ss[0], ss[-1]) if ss else "-"
        print("%-19s %6d %6d %6d %-11s %-21s %s"
              % (rule.key, cand, exercised, discrim, span(ds), verdict or "", note))

    if broken:
        print("\n" + "=" * 78)
        print("THE GATE -- an agent recorded the mechanic; did the PROSE detector find it?")
        print("FIXABLE: the prose names it and my pattern is too narrow. PROSE-SILENT: the")
        print("page never names it and the agent read it off the arithmetic -- NOT a bug.")
        print("=" * 78)
        for rule, miss in broken:
            nf = sum(1 for m in miss if m[3] == "FIXABLE")
            print("\n  %s -- %d agent-confirmed round(s) the detector misses "
                  "(%d FIXABLE, %d prose-silent)"
                  % (rule.key, len(miss), nf, len(miss) - nf))
            for eid, label, s, kind in miss[:args.show]:
                print("     %-13s ep%-8s S%-4s %s" % (kind, eid, s, label))
            if len(miss) > args.show:
                print("     ... and %d more" % (len(miss) - args.show))

    # ---- the frequency distribution the COMMON floor is drawn on
    print("\n" + "=" * 78)
    print("HOW COMMON IS EACH MECHANIC -- what the floor of %d excludes" % COMMON_FLOOR)
    print("=" * 78)
    buckets = [("10,000+", 10000, 10 ** 9), ("1,000-9,999", 1000, 10000),
               ("100-999", 100, 1000), ("20-99", COMMON_FLOOR, 100),
               ("under %d (PARKED)" % COMMON_FLOOR, 0, COMMON_FLOOR)]
    for name, lo, hi in buckets:
        here = sorted(r.key for r, c, *_ in rows if lo <= c < hi)
        print("  %-22s %2d  %s" % (name, len(here), ", ".join(here) or "-"))

    counts = collections.Counter(
        v.split(" ")[0] for _r, _c, _cs, _e, _es, _d, _ds, _n, v, _note in rows)
    print("\n  verdicts: " + ", ".join("%s=%d" % kv for kv in sorted(counts.items())))

    if args.select:
        picked, need, covered, hits = select(rows, struct, results, args.select)
        print("\n" + "=" * 78)
        print("NEXT TRIAL -- %d fresh episodes, chosen to exercise what is NOT confirmed"
              % len(picked))
        print("=" * 78)
        for key, (rule, (side, b), v) in sorted(need.items()):
            got = hits.get(key, 0)
            mark = ("%d episode(s)" % got) if got >= DISCRIM_MIN else (
                   "ONLY %d -- short of %d" % (got, DISCRIM_MIN) if got
                   else "NO FRESH EPISODE FOUND")
            print("  %-20s %-22s target: %-6s S%-3d  %s"
                  % (key, v, side, b, mark))
        print()
        for eid, season, gain in picked:
            print("  ep%-9s S%-4d %s" % (eid, season, ", ".join(gain)))
        short = [k for k in need if hits.get(k, 0) < DISCRIM_MIN]
        print("\n  %d of %d needy rules reach %d+ episodes; %d still short: %s"
              % (len(need) - len(short), len(need), DISCRIM_MIN, len(short),
                 ", ".join(sorted(short)) or "-"))

    nodet = [r for r, *_ in rows if r.loose is None]
    print("\n%d rule(s) in the table, %d with no detector, %d detector(s) refused."
          % (len(rows), len(nodet), len(broken)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
