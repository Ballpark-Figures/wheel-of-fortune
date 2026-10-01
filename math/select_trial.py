#!/usr/bin/env python3
"""Pick the episodes that carry a NAMED rule gap, so a trial settles something.

WHY NOT A RANDOM DRAW. 490 episodes have been extracted -- 7.7% of the corpus -- and they
produced n=2 for the Jackpot's cash value, n=2 for Top Dollar in Round 1, and n=0 for Top
Dollar in Round 4. A random 30-episode trial samples a rare mechanic about once. Settling a
rule that way means extracting most of the corpus to answer one question, and the corpus is
already indexed by round format and label, so the episodes carrying each mechanic can simply
be asked for.

**SELECTION IS NOT EXTRACTION.** This matches on labels, formats and prose keywords to decide
WHICH episodes to send, and nothing it finds is recorded as data. The LLM still reads the
round and every figure still has to survive the arithmetic identity. A keyword here that
misses an episode costs coverage of the trial; it cannot put a wrong number in the dataset.

YIELD IS WHAT TO MAXIMISE, not count. A mechanic only teaches us its value when the round's
own stated total leaves it as the ONLY unknown, so a round with a stated figure is worth far
more than one without, and `--need-total` prefers them.

    python3 math/select_trial.py --list
    python3 math/select_trial.py jackpot --n 30
    python3 math/select_trial.py overlap-tossup --n 30
"""
import argparse
import collections
import csv
import json
import pathlib
import random
import re
import sys

BASE = pathlib.Path(__file__).resolve().parent
STRUCT = BASE / "data" / "local" / "andynwof" / "structure.ndjson"
DET_TOSSUPS = BASE / "data" / "shared" / "tossups_andynwof.csv"
DET_BONUS = BASE / "data" / "shared" / "bonus_rounds_andynwof.csv"

# A round states a figure when the recap writes one for somebody. Deliberately loose: this
# only RANKS candidates, and a false positive costs nothing but a slightly worse draw.
HAS_TOTAL = re.compile(r"\bfor \$[\d,]|\blost \$[\d,]|\brisk(?:s|ed)? \$[\d,]"
                       r"|\$[\d,]+K? (?:round|solve)", re.I)


def episodes():
    for line in STRUCT.open(encoding="utf-8"):
        line = line.strip()
        if not line:
            continue
        try:
            yield json.loads(line)
        except json.JSONDecodeError:
            continue


def _det_tossup_eps():
    out = collections.Counter()
    if DET_TOSSUPS.exists():
        for r in csv.DictReader(DET_TOSSUPS.open(encoding="utf-8")):
            out[str(r["episode_id"])] += 1
    return out


def _bonus_outcome_missing():
    out = set()
    if DET_BONUS.exists():
        for r in csv.DictReader(DET_BONUS.open(encoding="utf-8")):
            if not (r.get("outcome") or "").strip():
                out.add(str(r["episode_id"]))
    return out


# Each target returns (matched, weight) for an episode. Weight breaks ties: more of the
# mechanic in one episode means more evidence per extracted episode.
def _wheel(d):
    return [r for r in (d.get("rounds") or []) if r.get("type") in ("wheel", "speed_up")]


def _fmt(r):
    return set((r.get("format") or "").split("|")) - {""}


def t_jackpot(d, ctx):
    """Rounds NAMED Jackpot. Kept for completeness, but see `jackpot-landing` below: this
    target is what wasted most of a 30-episode trial, because the round being named after a
    mechanic says nothing about whether the mechanic fired."""
    n = sum(1 for r in _wheel(d)
            if "jackpot" in _fmt(r) or "Jackpot" in (r.get("label") or ""))
    return n > 0, n


# SELECT ON THE MECHANIC FIRING, NOT ON THE ROUND NAMED AFTER IT. This is the single most
# expensive lesson of the 2026-09-30 trials. A dedicated 30-episode draw of Jackpot ROUNDS
# produced about seven actual landings and three usable observations, leaving the Jackpot's
# per-letter value at n=4 across every run we have -- because the Jackpot space is seldom
# landed on and 3,285 rounds merely carry its name. The same error, in the other direction,
# filled the Top Dollar trial with "the BANKRUPT near TD".
#
# A landing is the wedge named ADJACENT TO A LETTER: "$500 D via Jackpot", "two Jackpot L's",
# "a TD S". 657 episodes carry one, and 287 rounds whose only mention is a landmark are
# excluded. That is a four-fold yield improvement per episode extracted.
_JACKPOT_LAND = re.compile(
    r"(?:\$[\d,]+K? )?[A-Z](?:'s|s)? (?:via|on|w/ the|with the) (?:the )?Jackpot"
    r"|Jackpot [A-Z](?:'s|s)?\b"
    r"|(?:two|three|four|five|\d+) [A-Z](?:'s|s)? (?:via|on) (?:the )?Jackpot", re.I)
_JACKPOT_LOC = re.compile(r"(?:near|next to|beside|by)\s+(?:the\s+)?Jackpot", re.I)


def t_jackpot_landing(d, ctx):
    n = 0
    for r in _wheel(d):
        b = r.get("body") or ""
        if "ackpot" not in b:
            continue
        hits = len(_JACKPOT_LAND.findall(b)) - len(_JACKPOT_LOC.findall(b))
        if hits > 0:
            n += hits
    return n > 0, n


# TOP DOLLAR IS USUALLY NAMED AS A LANDMARK, NOT A PAYMENT, and matching it naively
# wasted most of a 30-episode trial. "the BANKRUPT near TD", "next to TD", "not quite to
# TD", "still on the wheel" all describe a spin that landed somewhere ELSE, using Top
# Dollar only to say where on the wheel. Measured on the first td-round4 draw: 19 locator
# mentions against 15 that might be payments, and several of those 15 were misses ON Top
# Dollar ("S for sorry on TD") which pay nothing either. Two of fifteen episodes actually
# priced it.
#
# So a locator mention is subtracted rather than counted. A round whose ONLY mention is a
# locator contributes nothing, which is the honest weight.
_TD_LOCATOR = re.compile(
    r"(?:near|next to|beside|by|not quite to|short of|past)\s+(?:the\s+)?"
    r"(?:TD|top dollar)|(?:TD|top dollar)[^.;!|]{0,20}still on the wheel", re.I)
_TD_ANY = re.compile(r"\bTD\b|Top Dollar", re.I)


def t_td_round4(d, ctx):
    # Round 4 specifically: the user reports Top Dollar is $5,000 there. Match the LABEL,
    # not a position count, because a round order with a merged round is not what its
    # labels say.
    n = 0
    for r in _wheel(d):
        lab = r.get("label") or ""
        if not re.search(r"\bRound 4\b|\bRd\.? ?4\b", lab):
            continue
        body = r.get("body") or ""
        total = len(_TD_ANY.findall(body))
        locators = len(_TD_LOCATOR.findall(body))
        if total - locators > 0:
            n += total - locators
    return n > 0, n


def t_top_dollar(d, ctx):
    n = sum(1 for r in _wheel(d)
            if re.search(r"\bTD\b|Top Dollar", r.get("body") or "", re.I))
    return n > 0, n


def t_gift_tag(d, ctx):
    n = sum(1 for r in _wheel(d) if re.search(r"gift tag", r.get("body") or "", re.I))
    return n > 0, n


def t_mystery_wedge(d, ctx):
    n = sum(1 for r in _wheel(d)
            if re.search(r"\bMW\b|\bMDW\b|Mystery Wedge", r.get("body") or "", re.I))
    return n > 0, n


def t_frenzy(d, ctx):
    n = sum(1 for r in (d.get("rounds") or []) if "frenzy" in _fmt(r))
    return n > 0, n


def t_triple_tossup(d, ctx):
    n = sum(1 for r in (d.get("rounds") or []) if "triple" in _fmt(r))
    return n > 0, n


def t_overlap_tossup(d, ctx):
    """Episodes the PATTERN extractor produced buzzes for -- the only way to measure
    agreement. Without overlap there is no oracle, only two unchecked opinions."""
    n = ctx["det_tossup"].get(str(d.get("id")), 0)
    return n > 0, n


def t_bonus_outcome(d, ctx):
    """Bonus rounds whose outcome the pattern extractor ABSTAINED on -- 75.4% of them."""
    if str(d.get("id")) not in ctx["bonus_missing"]:
        return False, 0
    return True, 1


def t_bankrupt_resume(d, ctx):
    """A bankrupt followed by MORE play in the same round. The recap's `lost` figure is a
    snapshot at the bankrupt, not a round total, and comparing it to all the calls can never
    close -- the structural error behind a chunk of the money failures."""
    n = 0
    for r in _wheel(d):
        b = r.get("body") or ""
        m = re.search(r"BANKRUPT", b)
        if m and len(b) - m.end() > 120:
            n += 1
    return n > 0, n


TARGETS = {
    "jackpot-landing": (t_jackpot_landing,
                        "rounds where the Jackpot was LANDED ON -- n=4 and the one that matters"),
    "jackpot": (t_jackpot, "Jackpot ROUNDS -- mostly no landing; see jackpot-landing"),
    "td-round4": (t_td_round4, "Top Dollar in Round 4 -- the corpus has NO case"),
    "top-dollar": (t_top_dollar, "Top Dollar anywhere -- value varies by round position"),
    "gift-tag": (t_gift_tag, "gift tags -- scattered; branded tags are not the $1,000 tag"),
    "mystery-wedge": (t_mystery_wedge, "Mystery Wedge -- $0 lost / $10,000 kept, n=7"),
    "frenzy": (t_frenzy, "Fortune Frenzy -- $1,000/puzzle from ONE episode"),
    "triple-tossup": (t_triple_tossup, "Triple Toss-Up -- $2,000/puzzle from ONE episode"),
    "overlap-tossup": (t_overlap_tossup, "where the pattern extractor FIRED -- the missing oracle"),
    "bonus-outcome": (t_bonus_outcome, "bonus rounds the pattern extractor abstained on"),
    "bankrupt-resume": (t_bankrupt_resume, "a bankrupt then more play -- the snapshot model"),
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("target", nargs="?", default=None)
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--n", type=int, default=30)
    ap.add_argument("--min-season", type=int, default=None)
    ap.add_argument("--max-season", type=int, default=None)
    ap.add_argument("--need-total", action="store_true", default=True,
                    help="prefer episodes whose matching rounds STATE a figure (default)")
    ap.add_argument("--any-round", dest="need_total", action="store_false")
    ap.add_argument("--exclude-extracted", action="store_true", default=True,
                    help="skip episodes already extracted (default)")
    ap.add_argument("--include-extracted", dest="exclude_extracted", action="store_false")
    ap.add_argument("--seed", type=int, default=0)
    args = ap.parse_args()

    if args.list or not args.target:
        print("TARGETS -- each names a rule gap and selects the episodes that carry it\n")
        for k, (_f, why) in TARGETS.items():
            print("  %-16s %s" % (k, why))
        print("\n  python3 math/select_trial.py <target> --n 30")
        return 0
    if args.target not in TARGETS:
        print("unknown target %r -- try --list" % args.target)
        return 2

    done = set()
    if args.exclude_extracted:
        for p in (BASE / "data/local/extraction").glob("*/results/*_task_*.json"):
            try:
                done.add(str(json.loads(p.read_text(encoding="utf-8")).get("episode_id")))
            except Exception:
                pass

    fn, why = TARGETS[args.target]
    ctx = {"det_tossup": _det_tossup_eps(), "bonus_missing": _bonus_outcome_missing()}
    hits = []
    total_matching = 0
    for d in episodes():
        s = d.get("season") or 0
        if args.min_season and s < args.min_season:
            continue
        if args.max_season and s > args.max_season:
            continue
        ok, w = fn(d, ctx)
        if not ok:
            continue
        total_matching += 1
        if str(d.get("id")) in done:
            continue
        if args.need_total:
            if not any(HAS_TOTAL.search(r.get("body") or "") for r in _wheel(d)):
                w = 0            # keep it, but rank it last
        hits.append((w, str(d.get("id")), s))

    # Order by evidence per episode, then deterministically shuffle within a weight so the
    # draw is not an artefact of corpus order (which is chronological).
    rnd = random.Random(args.seed)
    rnd.shuffle(hits)
    hits.sort(key=lambda h: -h[0])
    take = hits[:args.n]

    print("TARGET  %s -- %s" % (args.target, why))
    print("  episodes in the corpus carrying it : %d" % total_matching)
    print("  already extracted (skipped)        : %d"
          % (total_matching - len(hits)) if args.exclude_extracted else "")
    print("  selected                           : %d" % len(take))
    if take:
        ws = collections.Counter(w for w, _i, _s in take)
        print("  matching rounds per episode        : %s"
              % ", ".join("%sx%d" % (k, v) for k, v in sorted(ws.items(), reverse=True)))
        seas = sorted({s for _w, _i, s in take})
        print("  seasons                            : S%d-S%d" % (seas[0], seas[-1]))
    print()
    print(",".join(i for _w, i, _s in take))
    return 0


if __name__ == "__main__":
    sys.exit(main())
