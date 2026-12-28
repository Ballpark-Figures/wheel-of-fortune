"""The likeliest next letter from the board's patterns, each puzzle's greedy play order,
and the greedy alphabet TIER ORDER built from those orders.

THE NEXT LETTER is `regular.ipynb`'s rule ("The most likely second letter, from the
pattern the first consonant leaves" and "Next consonant now, or vowels first?"), made
fast enough to play every puzzle to the end:

  - With `called` letters called, every word on the board shows a PATTERN: called
    letters in place, `_` for every other letter, apostrophes and hyphens where they
    are. A word's chance of containing a letter is that letter's appearance rate over
    every word in the puzzle set with the same pattern (each occurrence of a word counts).
  - The puzzle's chance is 1 - the product over its words of (1 - that word's chance).
  - The likeliest letter is the one with the highest chance among those allowed and not
    yet called; a tie goes to the earlier letter alphabetically.

The notebook rebuilds its pattern groups over every word for each new `called` set,
which is fine for one or two letters and far too slow for whole games. `PatternRates`
finds a pattern's words directly among the words of the same shape. It must choose
EXACTLY what the notebook's `best_letter` chooses; `math/test_next_letter.py` checks
that against a verbatim copy of the notebook's code.

A PUZZLE'S PLAY ORDER (`play_order`) mirrors hangman's completion convention
(hangman `math/notebooks/letter_analysis.ipynb`, "Guess-order stats"): call the
likeliest letter, again and again, until the puzzle is DETERMINED, then append the
puzzle's remaining letters in order of first appearance. Hangman's game is determined
when one candidate word is left; here a puzzle is determined when every word's pattern
is shared by no other word in the puzzle set (or every letter is showing). A missed
letter still counts: it is part of `called`, so blanks now also say "not this letter".
`first` restricts the FIRST call only (e.g. to consonants); every later call may be any
letter.

THE TIER ORDER (`greedy_tier_order`) is ported from hangman's `greedy_min_pairs`
(letter_analysis.ipynb, "Greedily grow the set to minimise outside-before-set pairs";
wordle's `letter_explorer.ipynb` uses the same). Starting from the empty set, it adds,
step by step, the letter that MINIMISES `pairs_outside_before_set`: for each set letter,
the number of outside letters called before it, or, if the set letter is never called
for that puzzle, every outside letter that is. Ties go alphabetically. Each step also
reports `set_before_outside` (set-letter OCCURRENCES revealed before the first outside
letter) and `top2_diff` (the runner-up's pairs minus the winner's: how decisively the
letter won). Differences from the port: puzzles in place of words, every puzzle weighted
equally (hangman's uniform weighting), and capital letters.

Where the tier CUTS go is the user's call, read off the `top2_diff` gaps, as in hangman
and wordle (`wordle/math/tiers.py`: "a hand-made ranking, recorded, not computed").
"""
import string
import sys
from pathlib import Path
from bpkfigures.paths import repo

import numpy as np

LETTERS = string.ascii_uppercase
CONSONANTS = [l for l in LETTERS if l not in "AEIOU"]
_CODE = {ch: i for i, ch in enumerate(LETTERS)}


def letter_set(w):
    return {ch for ch in w if ch in _CODE}


def shape(w):
    """The word with every letter blank: what the board shows before any letter is called."""
    return "".join("_" if ch in _CODE else ch for ch in w)


class NoHistory(ValueError):
    """A word's pattern matches no word in the puzzle set, so it has no rates. Only a
    puzzle from outside the set can reach this (a puzzle's own words always match).
    `PatternRates(words, fallback=...)` gives such a pattern rates from another word
    list instead (the user's rule, 2026-11-06: hangman's frequency-weighted list, see
    `hangman_weights`); this is raised when that list has no match either, or when no
    fallback was given."""


HANGMAN_WORDLIST = repo("hangman") / "math"   # wherever it sits (bpkfigures.paths)


def hangman_weights():
    """{WORD: weight}: the hangman video's frequency-weighted word list (its
    `wordlist.freq_weights()`, the game cutoff zipf 2.5, weight round(10 ** zipf), each
    word's rate per billion), upper-cased. The FALLBACK for a word whose pattern no puzzle
    word has (the user's rule, 2026-11-06). Read from the hangman repo beside this one."""
    if not (HANGMAN_WORDLIST / "wordlist.py").exists():
        raise FileNotFoundError(f"hangman's word list is not at {HANGMAN_WORDLIST}: clone the hangman repo")
    sys.path.insert(0, str(HANGMAN_WORDLIST))
    try:
        import wordlist
    finally:
        sys.path.remove(str(HANGMAN_WORDLIST))
    return {w.upper(): k for w, k in wordlist.freq_weights().items()}


def letter_shares(texts, weights=None):
    """{letter: % of all letters}: every letter of every text in `texts` counted each time it
    occurs, `regular.ipynb`'s "frequency %" ("Letters by appearance and by frequency": a
    letter's share of all the letters in all the answers). With `weights` (one number per
    text, e.g. `hangman_weights()`'s rate per billion), each text's letters count that many
    times: the share of English text (scene 15, the user's approval 2026-11-10). Returns
    (shares, total letters counted)."""
    counts = np.zeros(len(LETTERS))
    for k, text in enumerate(texts):
        w = 1 if weights is None else weights[k]
        for ch in str(text).upper():
            if ch in _CODE:
                counts[_CODE[ch]] += w
    total = counts.sum()
    return {l: 100 * counts[i] / total for i, l in enumerate(LETTERS)}, total


class PatternRates:
    """Appearance rates by pattern over a list of words (each occurrence counts).

    `fallback` ({WORD: weight}, e.g. `hangman_weights()`): a word whose pattern matches no
    word in `words` takes its rates from the fallback words with that pattern instead, each
    weighted by its weight; `fallback_used` collects those (word, called) pairs. Without it
    (the default) such a word raises NoHistory, as before."""

    def __init__(self, words, fallback=None):
        self._fallback = None
        if fallback:
            by_shape = {}
            for x, k in fallback.items():
                if letter_set(x):
                    by_shape.setdefault(shape(x), []).append((x, k))
            self._fallback = {}
            for s, xs in by_shape.items():
                codes = np.array([[_CODE.get(ch, -1) for ch in x] for x, _ in xs], dtype=np.int16)
                pres = np.zeros((len(xs), 26))
                for i, (x, _) in enumerate(xs):
                    pres[i, [_CODE[ch] for ch in letter_set(x)]] = 1
                self._fallback[s] = (codes, np.array([k for _, k in xs], dtype=float), pres)
        self.fallback_used = set()
        groups = {}
        for w in words:
            if letter_set(w):
                groups.setdefault(shape(w), {}).setdefault(w, 0)
                groups[shape(w)][w] += 1
        self._shape = {}
        for s, counts in groups.items():
            uniq = list(counts)
            codes = np.array([[_CODE.get(ch, -1) for ch in w] for w in uniq], dtype=np.int16)
            pres = np.zeros((len(uniq), 26), dtype=np.int64)
            for i, w in enumerate(uniq):
                for ch in letter_set(w):
                    pres[i, _CODE[ch]] = 1
            self._shape[s] = (codes, np.array([counts[w] for w in uniq], dtype=np.int64), pres)
        self._cache = {}

    def rates(self, w, called):
        """(26 rates, how many word occurrences share w's pattern) under `called`."""
        key = (frozenset(called), "".join(ch if ch in called or ch not in _CODE else "_" for ch in w))
        if key not in self._cache:
            n = 0
            if shape(w) in self._shape:
                codes, counts, pres = self._shape[shape(w)]
                rows = self._same_pattern(w, called, codes)
                n = int(counts[rows].sum())
            if n:
                hits = counts[rows] @ pres[rows]
                self._cache[key] = ([int(h) / n for h in hits], n)
            elif self._fallback is not None and shape(w) in self._fallback:
                codes, weights, pres = self._fallback[shape(w)]
                rows = self._same_pattern(w, called, codes)
                total = weights[rows].sum()
                if not total:
                    raise NoHistory(f"neither the puzzles nor the fallback list have a word like "
                                    f"{key[1]} ({w}) with {''.join(sorted(called))} called")
                # n = 0: no puzzle word has this pattern (so it is never "seen only once")
                self._cache[key] = (list((weights[rows] @ pres[rows]) / total), 0)
                self.fallback_used.add((w, key[0]))
            else:
                raise NoHistory(f"no word in the puzzles looks like {key[1]} ({w}) "
                                f"with {''.join(sorted(called))} called")
        return self._cache[key]

    @staticmethod
    def _same_pattern(w, called, codes):
        """Which rows of `codes` (words of w's shape) show w's pattern under `called`."""
        cmask = np.zeros(27, dtype=bool)          # index -1 (a non-letter) stays False
        for ch in called:
            cmask[_CODE[ch]] = True
        wc = np.array([_CODE.get(ch, -1) for ch in w], dtype=np.int16)
        w_in = cmask[wc]
        x_in = cmask[codes]
        return (x_in == w_in).all(axis=1) & ((codes == wc) | ~w_in).all(axis=1)

    def _miss(self, words, called, allowed):
        """{letter: the chance it is in NONE of the words}, for each of `allowed` not yet
        called, and how many of the words have a pattern seen only once."""
        miss = {l: 1.0 for l in allowed if l not in called}
        once = 0
        for w in words:
            r, n = self.rates(w, called)
            once += n == 1
            for l in miss:
                miss[l] *= 1 - r[_CODE[l]]
        return miss, once

    def chances(self, words, called, allowed):
        """{letter: the puzzle's chance of containing it}, for each of `allowed` not yet
        called: 1 - the chance computed by `best_letter`, so the two always agree."""
        miss, _ = self._miss(words, called, allowed)
        return {l: 1 - m for l, m in miss.items()}

    def parts(self, words, called, allowed):
        """{letter: one part per word} for each of `allowed` not yet called: word 1's
        rate, then P(not in any earlier word) * the next word's rate, and so on (the
        split first_guess.stacked_chances makes, for scene 03's stacked bars). The parts
        sum to the letter's `chances`."""
        out = {l: [] for l in allowed if l not in called}
        none_yet = {l: 1.0 for l in out}
        for w in words:
            r, _ = self.rates(w, called)
            for l in out:
                out[l].append(none_yet[l] * r[_CODE[l]])
                none_yet[l] *= 1 - r[_CODE[l]]
        return out

    def best_letter(self, words, called, allowed):
        """The likeliest letter of `allowed` not yet called (a tie to the earlier letter),
        whether it was a tie, and how many of the words have a pattern seen only once."""
        miss, once = self._miss(words, called, allowed)
        best = min(miss.values())
        winners = sorted(l for l in miss if miss[l] == best)
        return winners[0], len(winners) > 1, once


def play_order(words, pr, first=LETTERS):
    """One puzzle's play order: the likeliest letter each call (the first from `first`),
    until the puzzle is determined; then its remaining letters by first appearance.
    Returns (order, calls) where `calls` is how many letters the greedy itself chose."""
    words = [w for w in words if letter_set(w)]
    present = set().union(*map(letter_set, words)) if words else set()
    called, order = set(), []
    while not present <= called:
        if all(pr.rates(w, called)[1] == 1 for w in words):
            break
        l, _, _ = pr.best_letter(words, frozenset(called), first if not order else LETTERS)
        order.append(l)
        called.add(l)
    calls = len(order)
    for w in words:
        for ch in w:
            if ch in _CODE and ch not in called:
                order.append(ch)
                called.add(ch)
    return order, calls


# Bump whenever `play_order` or the rule behind it changes, so saved play orders made by
# the old rule are not reused.
PLAY_VERSION = 1


def cached_plays(answers, rates, versions, directory):
    """Every puzzle's play order for each of `versions` ({name: first-call letters}),
    computed once and saved under `directory`, then read back on later runs.

    The file is named by a digest of the puzzle list, the versions and PLAY_VERSION, so
    different dates or puzzles, or a changed rule, compute afresh rather than reusing
    orders made for something else. Returns {name: (orders, occurrences, greedy_calls)}.
    """
    import hashlib
    import json
    import pathlib
    from bonus_analysis import answer_words

    answers = list(answers)
    stamp = json.dumps([PLAY_VERSION, answers, {k: "".join(v) for k, v in versions.items()}])
    digest = hashlib.sha256(stamp.encode()).hexdigest()[:16]
    path = pathlib.Path(directory) / f"play_orders_{digest}.json"
    if path.exists():
        saved = json.load(open(path))
        print(f"read saved play orders: {path.name} ({len(answers):,} puzzles)")
        return {k: ([list(o) for o in v["orders"]], v["occurrences"], v["greedy_calls"])
                for k, v in saved["versions"].items()}
    out = {}
    for name, first in versions.items():
        orders, occs, ncalls = [], [], []
        for a in answers:
            words = answer_words(a) or []
            order, n = play_order(words, rates, first)
            text = "".join(words)
            orders.append(order)
            occs.append([text.count(c) for c in order])
            ncalls.append(n)
        out[name] = (orders, occs, ncalls)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    json.dump({"play_version": PLAY_VERSION, "puzzles": len(answers),
               "versions": {k: {"orders": ["".join(o) for o in v[0]], "occurrences": v[1],
                                "greedy_calls": v[2]} for k, v in out.items()}}, open(tmp, "w"))
    tmp.replace(path)                                   # atomic: no half-written file
    print(f"computed and saved play orders: {path.name} ({len(answers):,} puzzles)")
    return out


def greedy_tier_order(orders, occurrences, verbose=True, gap_line=0.5):
    """Hangman's `greedy_min_pairs`, over puzzles. `orders[i]` is puzzle i's play order
    (letters); `occurrences[i][j]` how many times orders[i][j] occurs in the puzzle.
    Returns a list of row dicts: step, added, set, set_before_outside,
    pairs_outside_before_set, top2_diff. The printout leaves a blank line after any step
    whose `top2_diff` exceeds `gap_line` (hangman's 0.5), to make big gaps easy to see;
    it changes nothing in the result."""
    n = len(orders)
    maxlen = max((len(o) for o in orders), default=0)
    order_mat = np.full((n, maxlen), 26, dtype=np.int64)
    occ_mat = np.zeros((n, maxlen), dtype=np.int64)
    valid_len = np.zeros(n, dtype=np.int64)
    for i, (o, occ) in enumerate(zip(orders, occurrences)):
        order_mat[i, :len(o)] = [_CODE[c] for c in o]
        occ_mat[i, :len(occ)] = occ
        valid_len[i] = len(o)
    weight = np.ones(n)
    W = float(weight.sum())
    pos = np.arange(maxlen)
    valid = pos[None, :] < valid_len[:, None]
    in_L = np.zeros(27, dtype=bool)                    # index 26 = padding sentinel

    def pairs_total(inL):
        inL_seq = inL[order_mat]
        out_seq = valid & ~inL_seq
        before_out = np.cumsum(out_seq, axis=1) - out_seq
        old = (inL_seq * before_out).sum(axis=1)                # outside-before-alpha (called alphas)
        n_out = out_seq.sum(axis=1)                             # outside letters called
        k_missing = int(inL[:26].sum()) - inL_seq.sum(axis=1)   # in-set letters never called
        return float((weight * (old + k_missing * n_out)).sum())

    def before_total(inL):
        inL_seq = inL[order_mat]
        out_seq = valid & ~inL_seq
        has_out = out_seq.any(axis=1)
        first_out = np.where(has_out, out_seq.argmax(axis=1), valid_len)
        before_first = pos[None, :] < first_out[:, None]
        return float((weight * (occ_mat * before_first).sum(axis=1)).sum())

    rows, chosen, remaining = [], [], list(range(26))
    for step in range(26):
        scored = []
        for x in remaining:
            in_L[x] = True
            scored.append((pairs_total(in_L), x))
            in_L[x] = False
        scored.sort()                                  # (pairs, letter) ascending: ties alphabetical
        best_tot, best_x = scored[0]
        second_tot = scored[1][0] if len(scored) > 1 else None
        in_L[best_x] = True
        remaining.remove(best_x)
        chosen.append(best_x)
        p_avg = best_tot / W
        gap = (second_tot - best_tot) / W if second_tot is not None else np.nan
        b_avg = before_total(in_L) / W
        letter = LETTERS[best_x]
        setstr = "".join(sorted(LETTERS[c] for c in chosen))
        rows.append({"step": step + 1, "added": letter, "set": setstr,
                     "set_before_outside": round(b_avg, 4),
                     "pairs_outside_before_set": round(p_avg, 4),
                     "top2_diff": round(gap, 4) if second_tot is not None else np.nan})
        if verbose:
            print(f"  step {step + 1:2d}: +{letter}   set={setstr:<26}  "
                  f"set_before_outside={b_avg:7.4f}   pairs={p_avg:7.4f}   top2_diff={gap:7.4f}")
            if second_tot is not None and gap > gap_line:
                print()
    return rows
