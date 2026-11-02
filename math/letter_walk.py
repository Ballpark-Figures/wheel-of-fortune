"""The greedy letter walk: the likeliest next letter on a board, from how often each letter
appears in words with the same pattern -- shared by the regular-play notebook's strategy tables
and the special-wedges notebook's Express model (moved here from regular.ipynb 2026-10-31,
unchanged).

`LetterWalk(all_words)` indexes the corpus's words (every word of every puzzle, as
`bonus_analysis.answer_words` splits them). For a word and the letters called so far, a letter's
appearance rate is its share of the corpus words with the same PATTERN (the called letters in
place, every other letter blank), each word counted as often as it occurs. A puzzle's chance of
holding a letter is 1 - the product over its words of (1 - that rate).

`puzzle_answers(df)`: each puzzle's answer, upper-cased, once per puzzle, from the loader's calls.

`word_counts` / `expected_spaces` (added 2026-11-02 for the final-spin model): the same patterns,
but a letter's EXPECTED NUMBER OF SPACES -- its average count over the words with the pattern,
each word counted as often as it occurs -- summed over a puzzle's words. Nothing above changed.
`spaces_dist` gives the whole distribution of the spaces a letter fills, not just its mean.
"""
import string
from collections import Counter

import numpy as np

VOWELS = set('AEIOU')
LETTERS = string.ascii_uppercase
CONSONANTS = [l for l in LETTERS if l not in VOWELS]
_CODE = {l: i for i, l in enumerate(LETTERS)}      # a letter's index; 26 is anything but a letter
RATES_KEPT = 500_000                                # the cache is emptied when it reaches this many


def letter_set(w):
    return {ch for ch in w if ch in LETTERS}


def pattern_for(w, called):
    """The word as the board shows it once `called` are called: those letters in place, other letters `_`."""
    return ''.join(ch if ch in called or ch not in LETTERS else '_' for ch in w)


def puzzle_answers(df):
    """Each puzzle's answer in `df` (the loader's calls), upper-cased, once per puzzle."""
    return df.drop_duplicates(['episode_id', 'round_label'])['answer'].str.upper()


class LetterWalk:
    def __init__(self, all_words):
        # The corpus's words by SHAPE (the pattern with nothing called: length, apostrophes and
        # hyphens), each distinct word once, as arrays: its characters' codes, how many times it
        # occurs in all_words, and which letters it contains. Only words of a word's shape can
        # share its pattern.
        shapes = {}
        for x, k in Counter(x for x in all_words if letter_set(x)).items():
            shapes.setdefault(pattern_for(x, frozenset()), []).append((x, k))
        for shape, xs in shapes.items():
            has = np.zeros((len(xs), 26), dtype=np.int64)
            cnt = np.zeros((len(xs), 26), dtype=np.int64)
            for i, (x, _) in enumerate(xs):
                has[i, [_CODE[l] for l in letter_set(x)]] = 1
                for ch in x:
                    if ch in _CODE:
                        cnt[i, _CODE[ch]] += 1
            shapes[shape] = (np.array([[_CODE.get(ch, 26) for ch in x] for x, _ in xs], dtype=np.int8),
                             np.array([k for _, k in xs], dtype=np.int64), has, cnt)
        self._shapes = shapes
        self._rates = {}    # (called letters, pattern): (each letter's share of the words with that pattern, how many)
        self._counts = {}   # (called letters, pattern): each letter's average count in the words with that pattern
        self._dists = {}    # (called letters, pattern): each letter's distribution of counts in those words

    def _matching(self, w, called):
        """The words of w's shape with w's pattern under `called`: (mask, occurrences, has, cnt)."""
        codes, k, has, cnt = self._shapes[pattern_for(w, frozenset())]
        is_called = np.zeros(27, dtype=bool)
        is_called[[_CODE[l] for l in called]] = True
        target = np.array([_CODE[ch] if ch in called else -1 for ch in w], dtype=np.int8)
        # same pattern: a called letter exactly where w shows one, and nowhere else
        match = np.where(is_called[codes], codes == target, target == -1).all(axis=1)
        return match, k, has, cnt

    def word_rates(self, w, called):
        """The appearance rate of every letter, A to Z, for w's pattern under `called`, and how many
        words have that pattern."""
        key = (called, pattern_for(w, called))
        if key not in self._rates:
            match, k, has, _ = self._matching(w, called)
            n = int(k[match].sum())
            if len(self._rates) >= RATES_KEPT:
                self._rates.clear()
            self._rates[key] = ((k[match] @ has[match]) / n, n)
        return self._rates[key]

    def word_counts(self, w, called):
        """The average count of every letter, A to Z, in the words with w's pattern under `called`."""
        key = (called, pattern_for(w, called))
        if key not in self._counts:
            match, k, _, cnt = self._matching(w, called)
            if len(self._counts) >= RATES_KEPT:
                self._counts.clear()
            self._counts[key] = (k[match] @ cnt[match]) / int(k[match].sum())
        return self._counts[key]

    def word_count_dist(self, w, called):
        """P(a letter appears j times) in the words with w's pattern under `called`: a 26 x (most
        + 1) array, row a letter, column j."""
        key = (called, pattern_for(w, called))
        if key not in self._dists:
            match, k, _, cnt = self._matching(w, called)
            c, wt = cnt[match], k[match]
            out = np.array([(wt[:, None] * (c == j)).sum(axis=0) for j in range(c.max() + 1)]).T / wt.sum()
            if len(self._dists) >= RATES_KEPT:
                self._dists.clear()
            self._dists[key] = out
        return self._dists[key]

    def spaces_dist(self, words, called, letter):
        """P(the letter fills j spaces in the puzzle), j = 0, 1, ...: each word's distribution for
        its pattern, the words taken as independent (as `best_letter` takes them)."""
        out = np.array([1.0])
        for w in words:
            out = np.convolve(out, self.word_count_dist(w, called)[_CODE[letter]])
        return out

    def expected_spaces(self, words, called):
        """Each letter's expected number of spaces in the puzzle `words`, A to Z: its average count
        over the words sharing each word's pattern, summed over the words. A called letter's count
        is the spaces it already fills."""
        return sum(self.word_counts(w, called) for w in words)

    def best_letter(self, words, called, allowed):
        """The likeliest letter of `allowed` not yet called (a tie to the earlier letter), whether it
        was a tie, and how many of the words have a pattern seen only once."""
        miss = np.ones(26)                                       # chance that no word contains the letter
        once = 0
        for w in words:
            r, n = self.word_rates(w, called)
            once += n == 1
            miss *= 1 - r
        options = [l for l in LETTERS if l in allowed and l not in called]
        best = min(miss[_CODE[l]] for l in options)
        winners = [l for l in options if miss[_CODE[l]] == best]
        return winners[0], len(winners) > 1, once

    def play(self, words, present, f, open_after, consonants):
        """The letters called in a puzzle, in order, from its first consonant `f`: the likeliest
        consonant until `open_after` consonants are called, then the likeliest letter of all. It
        stops at the first letter not in the puzzle, or after the result of consonant number
        `consonants`. Also how many word lookups it made, how many had a pattern seen only once,
        and how many letter choices were ties."""
        letters, lookups, once, ties = [f], 0, 0, 0
        n = 1                                   # consonants called
        while letters[-1] in present and n < consonants:
            allowed = set(LETTERS) if open_after is not None and n >= open_after else CONSONANTS
            l, tie, o = self.best_letter(words, frozenset(letters), allowed)
            lookups += len(words)
            once += o
            ties += tie
            letters.append(l)
            n += l not in VOWELS
        return letters, lookups, once, ties
