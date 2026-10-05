#!/usr/bin/env python3
"""Every claim an extraction run filed, clustered, with how many INDEPENDENT shards agree.

848 claims across 14 runs is not reviewable one at a time, and reading them in file order
is how the same observation gets adjudicated five times and a lone real finding gets missed.
What makes them tractable is that a claim filed ONCE is a lead and the same claim from six
shards is a finding -- so everything here is counted in distinct EPISODES and distinct
SHARDS, never in claim rows, which inflate with shard count and with re-reads.

THE FIRST RUN OF THIS REPORT FOUND THAT THE BIGGEST CLUSTER WAS NOT A FINDING AT ALL.
82 of the 208 contradictions -- 39% -- were about two rules RULES.md had already settled in a
detailed section while its SUMMARY TABLE and the extraction spec still carried the old value.
Worse, the spec's worked example of how to FILE a claim used one of those stale rules as its
`rule` string, so shards copied it verbatim and the illustration became the most-filed claim
in the corpus. **A cluster's size is evidence about the DOCS as much as about the data**, and
the tell is a `rule` string repeated word for word across shards that never saw each other.

The clustering is by keyword and so is a judgement encoded in code. It is therefore built to
be unable to hide anything: every claim lands in exactly one bucket, UNCLUSTERED is a bucket
like any other, and its contents are printed in full rather than counted. A claim this report
does not understand must still be visible.

    python3 math/check.py claims
    python3 math/check.py claims contradiction      one kind
"""
import collections
import json
import pathlib
import re
import sys

BASE = pathlib.Path(__file__).resolve().parent.parent

# Ordered: the FIRST pattern whose every term appears in the rule-plus-observation text wins,
# so a more specific subject is listed before a more general one.
SUBJECTS = [
    ("'$X A and B singles' reading",    [("singles",)]),
    ("prize/trip per-letter cash",      [("prize", "trip"), ("per-letter", "per letter")]),
    ("gift tag value",                  [("gift tag",)]),
    ("house minimum / floor",           [("minimum", "floor")]),
    ("speed-up rate",                   [("speed-up", "speed up"), ("rate", "$1,")]),
    ("repeated vowel charge",           [("repeat", "repeated"), ("vowel",)]),
    ("speed-up vowel charge",           [("speed-up", "speed up"), ("vowel",)]),
    ("wild card value",                 [("wild card", "wc "),]),
    ("mystery wedge value",             [("mystery", "mw "), ("wedge", "flip", "decline")]),
    ("triple toss-up / sweep",          [("toss-up", "tossup", "sweep"), ("triple", "sweep")]),
    ("top dollar",                      [("top dollar", " td ")]),
    ("express",                         [("express",)]),
    ("free play / free spin",           [("free play", "free spin")]),
    ("1/2 car plate",                   [("car plate", "1/2 car", "half-car")]),
    ("$10K token",                      [("$10k", "10k wedge")]),
    ("jackpot",                         [("jackpot",)]),
    ("prize folding into a figure",     [("fold", "folds", "folding")]),
    ("at_risk / RULE 2b derivation",    [("at_risk", "rule 2b", "value_derived")]),
    # Carved out of UNCLUSTERED 2026-10-02, after its 75 claims were scanned for recurring
    # themes. Each of these had several independent finders and was invisible as a cluster.
    ("DL/TL letter multiplier",         [("dl", "tl", "double letter", "triple letter",
                                         "multiplier")]),
    ("bonus envelope / wheel display",  [("envelope", "whee")]),
    ("team labels as player",           [("team",), ("label", "player", "standings",
                                                     "initials")]),
    ("null cycle / INTACT marker",      [("null cycle", "intact", "aired dud")]),
    ("count-word notation",             [("pairing", "quartet", "quintet", "twin",
                                         "a pop", "count word")]),
    ("crossword word set",              [("crossword",)]),
    ("board vs answer",                 [("board",)]),
    # BEFORE the generic `bonus round`, or the post-solve CATEGORY bonus lands there purely
    # because its claims contain the word "bonus" -- which hid 20-odd already-addressed claims
    # inside the second-biggest open cluster and made it look like the bonus ROUND was the
    # problem. The tell was that the cluster's recurring terms were `category`, `puzzler`,
    # `answer` and `solve`, none of which belong to a bonus round.
    ("category/clue bonus answer",      [("bonus",), ("category", "clue", "puzzler",
                                                      "bonus answer", "bonus question",
                                                      "who said", "quotation", "slogan",
                                                      "next line", "where are we",
                                                      "fill in the")]),
    ("SAME LETTER bonus",               [("bonus",), ("same letter", "sl bonus", " sl ")]),
    ("bonus round",                     [("bonus",)]),
]


# ADJUDICATIONS, so a settled question stops being re-litigated by its own backlog. Without
# this the report pools every claim ever filed and a rule corrected days ago keeps showing up
# as the biggest cluster forever -- which is the same disease as the stale summary row that
# caused most of these claims: a record with no notion of "already answered".
#
# A subject listed here is NOT hidden. It is counted and printed exactly as before, with the
# verdict beside it, because a NEW claim against a settled rule is still worth seeing -- that
# is what the `newest run` column is for.
RESOLVED = {
    "prize/trip per-letter cash": (
        "2026-09-28, docs fixed 2026-10-01: $0/letter before ~S29, $500 from S29, WIRED. "
        "Most of this backlog came from the SPEC'S OWN claim EXAMPLE, which quoted the stale "
        "row as its `rule` string, so shards copied it verbatim."
        " RE-MEASURED 2026-10-04 after five census1 shards filed S29 prize letters closing at $0, and the published date (fandom wiki) is Sept 2012 = S30. check.py prize-boundary prices every S28-S31 prize round both ways: S29 closes ONLY at $500 in 11 rounds and ONLY at $0 in 2 (of 61); S28 is 2 vs 0 the other way. So the S29 boundary STANDS and the published date is a season late; the $0 closes are the exceptions, not the rule."
        " SETTLED BY THE USER 2026-10-04: trust the extracted rounds over the published date -- the boundary is S29."),
    "gift tag value": (
        "FULLY SETTLED AND WIRED IN BOTH ERAS as of 2026-10-02. PRE-S30: a flat $1,000 "
        "certificate with NO per-letter cash -- published (the $500-a-letter rule began Sept "
        "2012) and measured at $1,000 for every count from 1 to 5 with no scaling, 42 "
        "observations against 9 at $0. FROM S30: $1,000 of worth + count x a $500 space, 22 "
        "discriminating observations. The residual uncertainty in both eras is the FOLDING "
        "question -- whether the certificate sits inside the recapper's figure -- which runs "
        "about 82%, and pricing it makes the other 18% fail visibly rather than pass falsely."
        " REVIEWED 2026-10-04 (census1 sample, 14 new): nothing overturns it. One recap STATES a $1,200 tag (ep40839, S22) -- a stated worth, which like a stated floor wins over the default; the rest are the open folding question or a count-word notation case clustered here because a tag sat in the round (ep74642, ep831)."),
    "wild card value": (
        "2026-10-02: the landing pays $0 before S30 and $500/letter from S30, PUBLISHED -- the "
        "card moved to the green $500 next to top dollar in Season 30 and began paying $500 a "
        "consonant then. The code's old boundary of 33 was set where our SAMPLE first showed "
        "$500, not where the mechanic changed. The extra consonant pays the space you are "
        "standing on when you spend it, settled separately."),
    "mystery wedge value": (
        "2026-10-02: $500/letter before S22 and $1,000 from S22, STATED BY THE RECAPPER in the "
        "S22 premiere, ep62665 -- 'the Mystery Wedges increased from $500 to $1,000'. That also "
        "resolves the '$500 at S20' long filed as unexplained: it is simply the pre-S22 value. "
        "A FLIP is separate and still open -- see TODO.md; three early-era observations have it "
        "paying a PRIZE rather than $10,000."),
    "jackpot": (
        "TWO SEPARATE QUESTIONS, both now settled. (A) THE WIN CONDITION, 2026-10-02: the pot "
        "is won only if the solve is the VERY NEXT ACTION after the Jackpot letter -- 'in the "
        "same turn' is NOT enough, and that wording cost FIVE shards a contradiction each. "
        "Comparing the one win against two unclaimed cases shows the discriminator is the ORDER "
        "of calls, and the pot arithmetic confirms it: ep157015's pot grew $8,550 to $13,150, "
        "exactly the $600 + $3,500 + $500 of the solver's three post-Jackpot spins. She was "
        "feeding a pot she could no longer win. (B) THE LETTER VALUE, 2026-10-02: $0/letter  -- the wedge arrived in "
        "1996 where a letter 'received nothing, not even on a winning solve'. The code gated at "
        "23 with NO earlier value, so a pre-boundary letter blocked its whole round rather than "
        "pricing at $0, which is what three shards measured at S15, S16 and S22. Defunct after "
        "S30, so a JACKPOT tag at S31+ is an extraction error."),
    "SAME LETTER bonus": (
        "ADJUDICATED 2026-10-02: the value is SETTLED at `count x the space + $1,000 FLAT`, and "
        "FOUR of the claims filed as 'no rule covers this' are the rule WORKING -- their "
        "arithmetic divided by the count BEFORE subtracting the flat bonus, which is the one "
        "mistake the rule exists to prevent. Checked against the per-season space table, five "
        "of six figures decompose exactly to a real space once $1,000 is removed first. "
        "ep149263 is the single genuine exception, $3,250 over four G's, and is left open. "
        "ERA BOUNDARY SETTLED AND WIRED 2026-10-03, after a shard filed SAME LETTER failing at "
        "S28 against a rule whose every observation was S38+. It was right. The CATEGORY debuts "
        "at S28 -- the recapper says so outright, 'two new categories made their debut', and the "
        "only earlier mention is an S24 aside that it was not around back then -- and the BONUS "
        "starts at S32. Three lines agree: the wording shifts, with `SL Bonus` appearing zero "
        "times in 123 mentions across S28-S31 and dominating from S32; and the arithmetic over "
        "every stated SL total with a known count, against that season's own spaces, gives 41 "
        "needing NO bonus and zero needing one before S32, against 108 needing it after. The "
        "three apparent post-S32 counter-cases are the recapper stating the bonus SEPARATELY "
        "(`three B's for $1,800 + $1K`), which makes it 111 of 111. "
        "THE NOTATION QUESTION IS ALSO ANSWERED, AND THE PREVIOUS ANSWER HERE WAS WRONG: there "
        "are THREE notations, not two, and `value_form` CANNOT see the third -- a letters-only "
        "total looks identical to a bonus-inclusive one, and only the `+ $1K` wording separates "
        "them. So the agent records `sl_bonus` on the call and the money path reads it, the same "
        "architecture as the Jackpot pot and a folded category bonus."),
    "category/clue bonus answer": (
        "ADJUDICATED 2026-10-02 and a FIELD ADDED. A handful of categories carry a SECOND "
        "question asked after the solve -- QUOTATION, WHO SAID IT, WHERE ARE WE, CLUE, plus "
        "PUZZLER, SLOGAN, FILL IN THE NUMBER, NEXT LINE PLEASE. The value is an ERA SERIES, "
        "which is why it read for so long as 'an unnamed $3,000 bonus': $500 at S10-S11, "
        "$1,000 at S13, $2,000 at S14, $3,000 at S16-S23. It can be answered by someone OTHER "
        "than the solver. It sits OUTSIDE the round's call arithmetic, so it must never go in "
        "`stated_totals`. Record it in the new round-level `category_bonus` field."),
    "board vs answer": (
        "ADJUDICATED 2026-10-02 and NOTHING TO FIX -- this is the system working. All six "
        "shards filed the same shape, a board lighting one occurrence of a letter and blanking "
        "another, which a physical board cannot do. Measured by round type: a TOSS-UP does it "
        "38.7% of the time (1,118 of 2,888) and that is EXPECTED, because a toss-up reveals "
        "single CELLS in random order -- one shard filed it, checked five more, and retracted. "
        "On wheel/speed-up/bonus rounds the board is trustworthy 98-100% (38, 17 and 1 cases), "
        "so an impossible reveal there IS a real source defect. Of the 16 flagged rounds in the "
        "trial, 13 PASSED G1 and none failed: the extractors transcribed the answer-consistent "
        "reading and noted the defect, which is exactly right. Any future board check must "
        "exclude toss-ups or it convicts 1,118 correct rounds."),
    "floor vs a prize-taking solve": (
        "ADJUDICATED and GENERALISED 2026-10-02: the floor does not reach a solve where THE "
        "SOLVER takes ANY prize, not just a Prize Puzzle. Measured over every round whose prose "
        "says a minimum applied -- i.e. where the floor demonstrably fired -- the solver had "
        "taken a prize in 3 of 182 (2%). Two shards filed the general case three times, each "
        "pinned by standings, in Jackpot and ordinary rounds. Note two things the measurement "
        "had to be corrected for: a prize in ANOTHER player's hands does not suppress it (38 of "
        "191), and a sub-floor solve is not evidence by itself, since 80% of no-prize sub-floor "
        "solves show no floor either -- the floor is not automatic, it fires where the recap "
        "says so."),
    "'$X A and B singles' reading": (
        "ADJUDICATED 2026-10-04 and the SPEC WAS WRONG: '$X A and B singles' is PER LETTER, "
        "each call worth $X -- two consonants called separately take two spins. Over the 43 "
        "extracted rounds with this wording, G7 reconciles 34 per-letter against 22 joint; 15 "
        "close ONLY per-letter and 3 only jointly (two Prize Puzzle solves, one Crossword; check.py singles). '$X worth of two "
        "D's and two N's' stays ONE total. EXTRACTION_SPEC, ONE FIGURE GOVERNING TWO SEPARATE "
        "CALLS."),
    "repeated vowel charge": (
        "ADJUDICATED and WIRED 2026-10-02: a repeated VOWEL still costs $250, a repeated "
        "CONSONANT costs nothing. Buying a vowel is a purchase and the contestant paid whether "
        "or not the letter was already up. Measured over the extracted corpus: NINE player "
        "figures close only with the vowel repeat charged and ZERO close only at $0, with 19 "
        "consonant-repeat cases agreeing either way as a control. It was invisible because "
        "`count: 0` on a repeat left nothing distinguishing a vowel repeat from a consonant "
        "one."
        " REVIEWED 2026-10-04: one clean census1 close with NO charge (ep134387) against the 9-to-0 measurement; ep84787 was filed by its own reader as a possible snapshot. The rule stands."),
    "at_risk / RULE 2b derivation": (
        "ADJUDICATED 2026-10-02: the EXCLUSION stands but its STATED REASON was wrong, and six "
        "shards were right to keep filing. The spec said at_risk figures are 'quoted at a "
        "moment, not summed over the round'. Measured: at_risk IS an exact whole-run sum 167 of "
        "229 times (72.9%), while CHECKPOINT is 7 of 27 (26%) -- so the justification is false "
        "for one and true for the other, and condition 1 lumped them. The misses have one "
        "cause: a PRIZE WORTH folded in. Split by that, at_risk is exact 106 of 115 (92.2%) in "
        "prize-free rounds against 61 of 114 (53.5%) with a prize. The OPENING -- admitting "
        "at_risk in prize-free rounds -- is left to the user, because a RULE 2b derivation is "
        "marked `derived` and reconciles by construction, so the residual 8% would pass its own "
        "recompute with a wrong value."),
    "$10K token": (
        "ADJUDICATED 2026-10-04: the bare $10K wedge ran 1996-2008 (published), and the code "
        "already pays it $10,000 FLAT through S26. Census1 readers who closed it flat at S24 "
        "(twice) and S25 were RIGHT; what they contradicted was the BRIEF's 'at or before "
        "S23', which was where the evidence ended, not the wedge. Brief and RULES.md wording "
        "corrected."),
    "triple toss-up / sweep": (
        "ADJUDICATED 2026-10-04: ALREADY SETTLED in RULES.md -- a sweep pays $10,000 from S39 "
        "(3 x $2,000 + a $4,000 bonus), 3 x $2,000 before. Published (wheeloffortunehistory "
        "fandom, Toss-Ups) and matched by the census1 S41-S42 closes. Filed as a gap only because "
        "the run brief did not state it."),
    "free play / free spin": (
        "ADJUDICATED 2026-10-02, and they are two separate mechanics. FREE PLAY is priced by "
        "LETTER KIND -- $500 a consonant, $0 a vowel, published and confirmed by six shards. "
        "FREE SPIN is ERA-SPLIT: $0 per letter before S25, where the token is its own wedge "
        "(confirmed at S11, S14, S15 twice, S18, S24), and REFUSED from S25, where it becomes "
        "a PLATE on a cash space whose value varies -- $300 stated at S25 and S26, $500 at the "
        "S42 revival. Refusing costs 3 calls: 18 of the 21 S25+ calls carry a stated figure."
        " 2026-10-04: two census1 shards closed a Free Play VOWEL only at a $250 charge (ep9089, ep73520). The published rule is that the vowel is FREE, which the code applies; two closes against a published rule are filed as source anomalies, not a rule change."),
    "prize folding into a figure": (
        "ADJUDICATED 2026-10-02 and the answer is ERA-SPLIT. S21 ONWARD: the standings FOLD "
        "the prize's worth -- 87 of 88 decided transitions, 98.9%, safe to rely on. S10-S15: "
        "GENUINELY MIXED, 16 folded against 26 separate, so NOT a single rule and any money "
        "claim resting on folding in that era is unsafe. S16-S20: one decided observation in "
        "the whole window, no basis either way. A shard's hypothesis that the mixture is a "
        "consistent rule in disguise -- round figure excludes the worth, standings include it "
        "-- was TESTED AND REFUTED: the round figure's wording does not predict the verdict, "
        "both wordings appear on both sides in nearly the same ratio. The cross-tab is printed "
        "by `check.py prize-folding` so the refutation stays visible."),
    "house minimum / floor": (
        "THREE separate questions, all three adjudicated. (1) The speed-up RATE floor, "
        "2026-09-28: the `$2,000 S29-S34` figure is WITHDRAWN -- $2,000 occurs nowhere in "
        "that window, $1,500 is modal. (2) 'unnecessary house minimum' marks a round where "
        "the floor WAS applied -- EXTRACTION_SPEC, settled at n=5 after being wrong twice in "
        "opposite directions, and the claims in this cluster are what settled it. (3) The "
        "floor applies to CASH solves and not to a prize solve. What remains unknown is only "
        "WHY the recapper calls an applied floor 'unnecessary', and no gate depends on it. "
        "(4) ADDED 2026-10-02: the TEAM doubling applies from S23 only, not in every era -- "
        "`$2,000` appears 165 times in the corpus and never before S23, `$500` 132 times and "
        "never after S22, and two shards found two-person teams paid the plain era floor at "
        "S14 and S16."),
}


def _has(text, term):
    """Substring match, but WORD-BOUNDED for a short token.

    A two-letter token matched as a bare substring is a disaster: `tl` matches inside
    "settled" and `dl` inside "oddly", which invented a 27-episode DL/TL cluster out of
    claims whose only crime was using the word "settled". The real corpus has `DL` and `TL`
    exactly once each. Anything up to three characters therefore has to stand alone.
    """
    if len(term) <= 3:
        return re.search(r"(?<![a-z0-9])%s(?![a-z0-9])" % re.escape(term), text) is not None
    return term in text


def _subject(c):
    text = ((c.get("rule") or "") + " || " + (c.get("observed") or "")).lower()
    for name, groups in SUBJECTS:
        if all(any(_has(text, t) for t in grp) for grp in groups):
            return name
    return "UNCLUSTERED"


def _run_mtime(run):
    d = BASE / "data" / "local" / "extraction" / run
    try:
        return d.stat().st_mtime
    except OSError:
        return 0.0


def load():
    out = []
    root = BASE / "data" / "local" / "extraction"
    for run in sorted(root.iterdir()) if root.is_dir() else []:
        rd = run / "results"
        if not rd.is_dir():
            continue
        for f in sorted(rd.glob("claims_*.ndjson")):
            shard = "%s/%s" % (run.name, f.stem.replace("claims_", ""))
            for i, line in enumerate(f.read_text().splitlines(), 1):
                if not line.strip():
                    continue
                try:
                    c = json.loads(line)
                except Exception:
                    out.append({"kind": "UNPARSEABLE", "episode_id": None,
                                "observed": "%s line %d" % (f.name, i),
                                "confidence": "", "_shard": shard})
                    continue
                c["_shard"] = shard
                out.append(c)
    return out


def main(kind=None):
    claims = load()
    print("claims loaded: %d across %d shard(s)"
          % (len(claims), len({c["_shard"] for c in claims})))
    bad = [c for c in claims if c.get("kind") == "UNPARSEABLE"]
    if bad:
        print("  UNPARSEABLE: %d -- %s" % (len(bad), [c["observed"] for c in bad][:5]))
    by_kind = collections.Counter(c.get("kind") for c in claims)
    print("  by kind: %s" % dict(by_kind))

    kinds = [kind] if kind else ["contradiction", "gap", "source_defect"]
    for k in kinds:
        sel = [c for c in claims if c.get("kind") == k]
        if not sel:
            continue
        g = collections.defaultdict(lambda: {"eps": set(), "shards": set(),
                                             "conf": collections.Counter(), "rows": []})
        for c in sel:
            d = g[_subject(c)]
            d["eps"].add(c.get("episode_id"))
            d["shards"].add(c["_shard"])
            d["conf"][c.get("confidence")] += 1
            d["rows"].append(c)
        print("\n" + "=" * 78)
        print("%s -- %d claim(s), %d episode(s), %d shard(s)"
              % (k.upper(), len(sel), len({c.get("episode_id") for c in sel}),
                 len({c["_shard"] for c in sel})))
        print("=" * 78)
        # The NEWEST-RUN column is the automatic guard, and it needs no upkeep: only the most
        # recent cohort of shards saw the current docs, so a cluster with 60 claims and ZERO
        # from the newest run is a backlog, while one with claims in the newest run is live.
        newest = max((c["_shard"].split("/")[0] for c in claims), key=_run_mtime, default="")
        print("  newest run by mtime: %s -- a cluster with no claims there is BACKLOG\n"
              % newest)
        print("  %-34s %5s %6s %7s %7s  %s"
              % ("subject", "eps", "shards", "claims", newest[:7], "confidence"))
        for name, d in sorted(g.items(), key=lambda kv: -len(kv[1]["eps"])):
            fresh = sum(1 for c in d["rows"] if c["_shard"].split("/")[0] == newest)
            print("  %-34s %5d %6d %7d %7d  %s"
                  % (name, len(d["eps"]), len(d["shards"]), len(d["rows"]), fresh,
                     dict(d["conf"])))
            if name in RESOLVED:
                print("       ADJUDICATED: %s" % RESOLVED[name])
        # UNCLUSTERED IS PRINTED IN FULL. A claim the clustering does not understand is
        # exactly the one most likely to be the real finding, so it is never just a count.
        unc = g.get("UNCLUSTERED")
        if unc:
            print("\n  UNCLUSTERED %s claims, in full (%d):" % (k, len(unc["rows"])))
            for c in unc["rows"]:
                print("     ep%-8s %-26r %s"
                      % (c.get("episode_id"), str(c.get("round_label"))[:26],
                         str(c.get("observed"))[:120]))
    return 0


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:]))
