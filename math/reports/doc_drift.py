#!/usr/bin/env python3
"""Does what the DOCS say about each wedge agree with what the CODE actually prices?

THE SINGLE LARGEST SOURCE OF WASTED EXTRACTION EFFORT IN THIS PROJECT, measured. Of the 208
contradictions filed across every run to date, **82 -- thirty-nine percent -- were about two
rules that were already settled**, and the only reason they kept being filed is that a SUMMARY
TABLE or the extraction spec still carried the old value while the detailed section 160 lines
below had the right one. An extraction agent reads the table. It does not read the section.

The failure has a shape, and it recurred eight times in one day:

  * `Prize / trip` -- the summary row said "no per-letter cash" with a pointer to the
    resolution 900 lines down. 55 episodes across 22 shards re-derived it.
  * `Gift tag` -- the summary row said UNSETTLED for a day after the section settled it.
    27 episodes.
  * `Mystery Wedge` -- a notation cell read "pays nothing in S43 ... unresolved" while the
    face row three rows above records that exact claim as REFUTED by a same-season close.
  * `EXTRACTION_SPEC.md` -- two sentences asserting the stale prize and gift-tag rules as
    fact, and, worst of all, its worked EXAMPLE of how to file a claim used a stale rule as
    its `rule` string, so shards copied it verbatim.

So this check asks one question per wedge the code prices: does the docs' text for that wedge
contain the number the code uses, and does it avoid words that mean "we do not know"? It is a
TEXT check and so it is approximate -- a miss is a prompt to read the row, never a verdict.
That is the right trade: a false alarm costs ten seconds and a silent drift costs 55 episodes.

    python3 math/check.py doc-drift
"""
import pathlib
import re
import sys

BASE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE))
import validate_extraction as V  # noqa: E402

# Words that mean "we have not decided". A row carrying one of these for a wedge the code
# PRICES is a contradiction between the docs and the pipeline, whichever one is right.
UNSURE = ("unsettled", "unresolved", "not priced", "withdrawn", "unknown",
          "no evidence", "cannot discriminate")

# How each `_WEDGE_CASH` key is written in the prose tables.
ALIASES = {
    "MYSTERY": ("Mystery Wedge", "Mystery"),
    "WC": ("Wild Card",),
    "MDW": ("Million Dollar Wedge",),
    "FREE SPIN": ("Free Spin",),
    "EXPRESS": ("Express",),
    "JACKPOT": ("Jackpot",),
    "SURPRISE": ("SURPRISE", "Surprise"),
    "10K": ("$10K (bare)", "$10K"),
    "10K PLATE": ("$10K (bare)", "$10K"),
}


def claims_value_season(line, since):
    """False when the row makes a value claim but names no season, for a season-gated wedge.

    None when the question does not apply -- the wedge is not gated, or the row makes no
    value claim at all.
    """
    if not since or "$" not in line:
        return None
    # A ROW THAT DEFERS IS NOT MAKING AN INDEPENDENT CLAIM, so it need not repeat the era. The
    # secondary tables say "settled above" or "see below" precisely to avoid restating a rule in
    # two places, and flagging them would leave this tripwire with a permanent backlog of eight
    # findings -- which is how a tripwire gets ignored. A row marked historical or struck
    # through is likewise describing a superseded value on purpose.
    low = line.lower()
    if any(t in low for t in ("settled above", "see below", "see the", "historical",
                              "superseded", "~~", "refuted")):
        return None
    # `S24`, `S24-S30`, `from S24`, `Season 24`, or a bare year that implies the era.
    return bool(re.search(r"\bS\s?%d\b|\bSeason\s+%d\b" % (since, since), line, re.I))


def _rows(path, names):
    """Markdown table rows whose FIRST cell names this wedge."""
    out = []
    for i, line in enumerate(path.read_text().splitlines(), 1):
        if not line.startswith("|"):
            continue
        cells = [c.strip() for c in line.strip("|").split("|")]
        if not cells:
            continue
        first = re.sub(r"[*`~]", "", cells[0]).strip()
        if any(first == n or first.lower() == n.lower() for n in names):
            out.append((i, line))
    return out


def main():
    rules = BASE / "RULES.md"
    spec = BASE / "EXTRACTION_SPEC.md"
    findings = 0
    print("wedges the CODE prices, against what the DOCS say about them\n")
    for key, spec_tuple in sorted(V._WEDGE_CASH.items()):
        amount, mode, since = spec_tuple[0], spec_tuple[1], spec_tuple[2]
        # A `plate` row's amount is the pair (worth, space), so BOTH numbers have to appear
        # in the docs row -- a row naming only one of them is describing half the rule. This
        # report RAISED rather than reporting when the gift tag was wired, because it formatted
        # the amount with %d; an exception in a check is itself a finding, which is why
        # check.py keeps going and prints it.
        nums = list(amount) if isinstance(amount, tuple) else [amount]
        names = ALIASES.get(key, (key,))
        rows = _rows(rules, names)
        print("%-11s code: %s %s%s   (%d doc row(s))"
              % (key, " + ".join("$%s" % v for v in nums), mode,
                 " from S%s" % since if since else "", len(rows)))
        if not rows:
            print("     NO DOC ROW -- the pipeline prices a wedge the tables never mention")
            findings += 1
            continue
        for ln, line in rows:
            low = line.lower()
            # Does the row carry the code's figure at all? `$0` is written many ways, so a
            # zero-priced wedge is exempted from the number test and only checked for doubt.
            # ONLY A ROW THAT MAKES A VALUE CLAIM IS TESTED FOR THE VALUE, and a row makes one
            # only if it contains a `$`. Without this gate the check reads the PREVALENCE
            # tables -- `| Express | 99 | 98 | 100 | 100 | 100 | CURRENT |` is mentions per
            # season, not money -- and reported seven findings out of nine that were noise. A
            # tripwire with that ratio gets ignored, which is the only way it can fail.
            # THE ERA GATE DRIFTS TOO, AND IT DRIFTED UNSEEN. This report passed clean while
            # RULES.md said the Jackpot paid $500/letter from S23 and the Wild Card from S33,
            # when the published boundaries are S24 and S30 -- because only the AMOUNT was
            # checked. An era gate is half the rule: $500 a letter from the wrong season is a
            # wrong value on every season in between. So a row making a value claim about a
            # wedge the code gates by season must NAME that season.
            if claims_value_season(line, since) is False:
                print("     RULES.md:%d  does not name the season gate S%s -- %s"
                      % (ln, since, line.strip()[:88]))
                findings += 1
            claims_value = "$" in line
            bare = line.replace(",", "")
            missing = [v for v in nums
                       if v and ("%d" % v) not in bare and "{:,}".format(v) not in line]
            has_num = (not claims_value) or not missing
            doubt = [w for w in UNSURE if w in low]
            # A struck-through or explicitly REFUTED cell is a CORRECTED row, not a drifting
            # one -- that is what a good correction looks like and it must not be flagged.
            corrected = "refuted" in low or "~~" in line
            if not has_num:
                print("     RULES.md:%d  does NOT contain %s -- %s"
                      % (ln, " and ".join("$%s" % v for v in missing), line.strip()[:92]))
                findings += 1
            if doubt and not corrected:
                print("     RULES.md:%d  says %s for a wedge the code PRICES -- %s"
                      % (ln, "/".join(doubt), line.strip()[:88]))
                findings += 1
    # The spec is what an extraction agent actually reads end to end, so a stale assertion
    # there costs more than one in RULES.md.
    print("\nEXTRACTION_SPEC.md assertions worth re-reading:")
    hits = 0
    for i, line in enumerate(spec.read_text().splitlines(), 1):
        low = line.lower()
        # A line QUOTING the stale phrase inside backticks is a warning ABOUT it, not an
        # assertion OF it -- the spec now carries exactly such a warning, and flagging it
        # forever would train the reader to ignore this section.
        if "`" in line and ("no per-letter cash" in low):
            continue
        if "pays no per-letter" in low or "no per-letter cash" in low:
            print("     :%d  %s" % (i, line.strip()[:104]))
            hits += 1
    if not hits:
        print("     none found")
    print("\n%d finding(s). Each one is a row to READ, not a verdict -- this is a text "
          "check." % findings)
    return 0


if __name__ == "__main__":
    sys.exit(main())
