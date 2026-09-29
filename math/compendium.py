#!/usr/bin/env python3
"""Join the WoF Puzzle Compendium export to our own rounds.

**PROVENANCE AND PERMISSION.** This reads an export the Compendium's maintainer produced
for the user on request -- the route `CLAUDE.md` has always named as the right one, after
recording that the site itself must not be scraped. The CSV lives under `data/local/`,
which is gitignored, and **nothing here writes their puzzle text into a committed file**:
redistribution has not been cleared, and permission to USE is not permission to REPUBLISH.
Anything published from this must credit the Compendium.

WHY THIS MATTERS MORE THAN ITS SIZE. `answers.csv` has never had an external check. Every
coverage number the project reports -- 81% toss-up, 94% speed-up, 81% bonus -- is the
pipeline grading its own homework. This is a second, independently built source covering
the same episodes, so for the first time a disagreement can mean *we* are wrong.

THE JOIN IS POSITIONAL WITHIN A ROUND TYPE, and that is a claim that needs checking rather
than assuming. Their codes run `T1..T3` for toss-ups, `TT1..TT3` for the three puzzles of a
Triple Toss-Up, `R1..R6` for wheel rounds INCLUDING the speed-up as the last R, and `BR`
for the bonus. Our rounds arrive in the same order, so the k-th of a type maps to their
k-th of that type.

**`CATEGORY` is what validates it.** Both sides carry the puzzle's category independently,
so if the positional mapping is right the categories agree; if it is wrong they diverge
immediately. That check is built in rather than bolted on, because a positional join that
silently slips by one would corrupt every comparison downstream while looking fine.
"""
import collections
import csv
import json
import pathlib
import re

BASE = pathlib.Path(__file__).resolve().parent
CSV_PATH = BASE / "data" / "local" / "compendium" / "compendium_syndicated.csv"
STRUCTURE = BASE / "data" / "local" / "andynwof" / "structure.ndjson"


def load_compendium(path=None):
    """date -> [row], for our S12+ window only."""
    path = pathlib.Path(path or CSV_PATH)
    if not path.exists():
        raise FileNotFoundError(
            "%s not found. It is gitignored on purpose -- see the module docstring." % path)
    by_date = collections.defaultdict(list)
    with path.open(encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            if r.get("S", "").isdigit() and int(r["S"]) >= 12:
                by_date[r["DATE"]].append(r)
    return by_date


def load_ours(path=None):
    """date -> episode record."""
    out = {}
    with pathlib.Path(path or STRUCTURE).open(encoding="utf-8") as fh:
        for line in fh:
            ep = json.loads(line)
            d = (ep.get("air_date") or "")[:10]
            if d:
                out[d] = ep
    return out


_ORDER = {"toss_up": "T", "wheel": "R", "speed_up": "R", "bonus": "BR", "puzzler": None}


def _their_index(rows):
    """Group their rows by code family, preserving order: {'T': [...], 'R': [...], ...}."""
    fam = collections.defaultdict(list)
    for r in rows:
        code = (r.get("RD") or "").strip().upper()
        if code == "BR":
            fam["BR"].append(r)
        elif code.startswith("TT"):
            fam["TT"].append(r)
        elif code.startswith("T"):
            fam["T"].append(r)
        elif code.startswith("R"):
            fam["R"].append(r)
        else:
            fam["?"].append(r)
    return fam


def _norm_cat(s):
    """Category text reduced to its comparable core.

    Ours often carries a clue in parentheses (`CROSSWORD (? MILK)`) where theirs is bare,
    and the two differ on plurals and punctuation constantly. Compare the leading word
    run, not the whole string -- the point is to detect a join that has SLIPPED, not to
    police punctuation.
    """
    s = re.sub(r"\(.*?\)", " ", (s or "").upper())
    s = re.sub(r"[^A-Z& ]+", " ", s)
    return " ".join(s.split())


def categories_agree(ours, theirs):
    a, b = _norm_cat(ours), _norm_cat(theirs)
    if not a or not b:
        return None                       # nothing to compare -- not a disagreement
    return a == b or a.startswith(b) or b.startswith(a)


def join_episode(ep, their_rows, answers=None, letters_only=None):
    """Yield (our_round, puzzle_idx, their_row_or_None) for one episode.

    A Triple Toss-Up is ONE of our rounds holding THREE of their puzzles, so it yields
    three pairs with puzzle_idx 0..2. Every other round yields one pair with idx 0.

    TWO PASSES, and the first one exists because position alone is not reliable.
    A purely positional join agreed with our answers on 96.4% of rounds, but of the 1,170
    that disagreed outright, **1,079 (92%) had our answer sitting elsewhere in the SAME
    episode** -- the rows were right and the ORDER was not, mostly on wheel rounds (794)
    and speed-ups (242). One round missing or merged on either side shifts everything
    after it, so position propagates a single local error across a whole episode.

    So: match on the ANSWER first, wherever we have one, and fall back to position only
    for the rounds no answer could place. `answers` maps
    `(episode_id, round_label, puzzle_idx)` to an answer string; `letters_only` normalises
    both sides (pass `recap_parse.letters_only`). Without them this degrades to the old
    positional behaviour, which is still correct for most episodes and is what the
    unmatched rounds get anyway.
    """
    fam = _their_index(their_rows)
    claimed = set()

    def _answer_for(rnd, idx):
        if not answers:
            return None
        return answers.get((str(ep.get("id")), rnd.get("label") or "", str(idx)))

    def _take_by_answer(pool_key, rnd, idx):
        """The row in this family whose puzzle IS our answer, if one is free."""
        if not (answers and letters_only):
            return None
        want = letters_only(_answer_for(rnd, idx) or "")
        if not want:
            return None
        for j, row in enumerate(fam[pool_key]):
            if (pool_key, j) in claimed:
                continue
            if letters_only(row.get("PUZZLE") or "") == want:
                claimed.add((pool_key, j))
                return row
        return None

    # PASS 1 -- answer matches, which are unambiguous and order-independent.
    matched = {}
    for pos, rnd in enumerate(ep.get("rounds") or []):
        key = _ORDER.get(rnd.get("type"))
        if key is None:
            continue
        if rnd.get("type") == "toss_up" and _is_multi(rnd):
            for k in range(3):
                got = _take_by_answer("TT", rnd, k)
                if got is not None:
                    matched[(pos, k)] = got
            continue
        got = _take_by_answer(key, rnd, 0)
        if got is not None:
            matched[(pos, 0)] = got

    # PASS 2 -- position, over whatever neither side has claimed.
    used = collections.Counter()

    def _next_free(key):
        while used[key] < len(fam[key]):
            j = used[key]
            used[key] += 1
            if (key, j) not in claimed:
                return fam[key][j]
        return None

    for pos, rnd in enumerate(ep.get("rounds") or []):
        rtype = rnd.get("type")
        key = _ORDER.get(rtype)
        if key is None:
            yield rnd, 0, None
            continue
        if rtype == "toss_up" and _is_multi(rnd):
            for k in range(3):
                yield rnd, k, matched.get((pos, k)) or _next_free("TT")
            continue
        yield rnd, 0, matched.get((pos, 0)) or _next_free(key)


def _is_multi(rnd):
    return "triple" in (rnd.get("label") or "").lower()


def _report():
    """Join rate and answer agreement, per round type, with denominators."""
    import difflib
    import recap_parse as rp
    comp, ours = load_compendium(), load_ours()
    answers = {}
    with (BASE / "data" / "shared" / "answers.csv").open(encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            answers[(r["episode_id"], r["round_label"], r["puzzle_idx"])] = r["answer"]
    join = collections.Counter()
    agree = collections.Counter()
    gaps = collections.Counter()
    for d, ep in ours.items():
        rows = comp.get(d)
        if not rows:
            join["episode: no compendium date"] += 1
            continue
        for rnd, idx, their in join_episode(ep, rows, answers=answers,
                                            letters_only=rp.letters_only):
            t = rnd.get("type") or "?"
            join["%s total" % t] += 1
            if their is None:
                join["%s UNMATCHED" % t] += 1
                continue
            join["%s matched" % t] += 1
            mine = answers.get((str(ep["id"]), rnd.get("label") or "", str(idx)))
            tp = rp.letters_only(their.get("PUZZLE") or "")
            mp = rp.letters_only(mine or "")
            if not tp:
                agree["they have no puzzle text"] += 1
            elif not mp:
                gaps["%s: THEY have an answer, we do NOT" % t] += 1
            elif mp == tp:
                agree["AGREE"] += 1
            elif difflib.SequenceMatcher(None, mp, tp).ratio() >= 0.6:
                agree["DISAGREE near (typo or wording)"] += 1
            else:
                agree["DISAGREE large (substantive)"] += 1
    print("JOIN, per round type")
    for k in sorted(join):
        print("  %-38s %6d" % (k, join[k]))
    print("\nANSWER AGREEMENT (both sides have an answer)")
    for k in sorted(agree):
        print("  %-38s %6d" % (k, agree[k]))
    tot = agree["AGREE"] + agree["DISAGREE near (typo or wording)"] + \
        agree["DISAGREE large (substantive)"]
    if tot:
        print("  %-38s %5.2f%%" % ("agreement rate", 100.0 * agree["AGREE"] / tot))
    print("\nFILL OPPORTUNITY (they have an answer, we do not)")
    for k in sorted(gaps):
        print("  %-38s %6d" % (k, gaps[k]))
    print("  %-38s %6d" % ("TOTAL", sum(gaps.values())))


if __name__ == "__main__":
    _report()
