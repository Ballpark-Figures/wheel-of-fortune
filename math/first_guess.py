"""The first guess from a puzzle's word structure alone: each letter's appearance rate by word
length (and by apostrophe shape), and each puzzle's likeliest letter, treating its words as
independent. Moved here from regular.ipynb ("Letters by appearance, for each word length",
"... for each apostrophe word shape", "The most likely consonant from the puzzle's word
structure") 2026-11-05, unchanged, so scene 03's data module reads the same numbers.

  - A word's chance of containing a letter is that letter's appearance rate over every word of
    its length (letters only; a word with an apostrophe uses its SHAPE instead, every letter `_`
    and the apostrophe in place). Each word counts once every time it occurs.
  - The puzzle's chance is 1 - the product over its words of (1 - that word's chance).
  - The top letter is the one with the highest chance; a tie goes to the earlier letter
    alphabetically.

The rates come from the same puzzles they judge, as in the notebook.
"""
import string
from collections import Counter

from bonus_analysis import answer_words

LETTERS = list(string.ascii_uppercase)
CONSONANTS = [l for l in LETTERS if l not in 'AEIOU']


def letter_set(w):
    return {ch for ch in w if ch in string.ascii_uppercase}


def n_letters(w):
    return sum(ch in string.ascii_uppercase for ch in w)


def shape(w):
    return ''.join('_' if ch in string.ascii_uppercase else ch for ch in w)


def puzzles(frame):
    """One row per puzzle (episode, round) of a loader frame, in the frame's order."""
    return frame.drop_duplicates(['episode_id', 'round_label'])


def puzzle_answers(frame):
    """Each puzzle's answer, upper-cased."""
    return puzzles(frame)['answer'].str.upper()


def word_groups(answers):
    """(all_words, by_len, by_shape): every word of every answer; the letter sets of the words
    without an apostrophe, by length; and those with one, by shape."""
    all_words = [w for a in answers for w in answer_words(a) or []]
    by_len = {}
    for w in all_words:
        if "'" in w:
            continue
        ls = letter_set(w)
        if ls:
            by_len.setdefault(n_letters(w), []).append(ls)
    by_shape = {}
    for w in all_words:
        if "'" in w:
            by_shape.setdefault(shape(w), []).append(letter_set(w))
    return all_words, by_len, by_shape


def letter_rankings(answers):
    """(appear, freq): regular.ipynb's "Letters by appearance and by frequency" (cell 23),
    moved here unchanged 2026-11-18 for the bonus video's card. `appear`: the % of answers
    holding each letter at least once; `freq`: each letter's share of all the letters in all
    the answers, counting every occurrence. Each a list of (letter, %), highest first (pandas'
    sort_values order, as the notebook)."""
    import pandas as pd
    letters_in = [[ch for ch in a if ch in string.ascii_uppercase] for a in answers]
    appear = pd.Series({l: 100 * sum(l in ls for ls in letters_in) / len(letters_in)
                        for l in string.ascii_uppercase})
    counts = pd.Series(Counter(ch for ls in letters_in for ch in ls)).reindex(
        LETTERS, fill_value=0)
    freq = 100 * counts / counts.sum()
    return ([(l, float(v)) for l, v in appear.sort_values(ascending=False).items()],
            [(l, float(v)) for l, v in freq.sort_values(ascending=False).items()])


def shares(sets):
    """{letter: % of the sets that contain it}, every letter."""
    return {l: 100 * sum(l in s for s in sets) / len(sets) for l in LETTERS}


def ranked(share):
    """[(letter, %)] for the letters with a share above 0, highest first, ties alphabetical."""
    return [(l, v) for v, l in sorted(((v, l) for l, v in share.items() if v > 0),
                                      key=lambda t: (-t[0], t[1]))]


def rates(groups, letters=CONSONANTS):
    """{key: {letter: share of the group's words that contain it}}."""
    return {k: {c: sum(c in s for s in sets) / len(sets) for c in letters}
            for k, sets in groups.items()}


def word_rate(w, by_len_r, by_shape_r):
    """A word's {letter: chance of containing it}: its shape's rates if it has an apostrophe,
    else its length's."""
    return by_shape_r[shape(w)] if "'" in w else by_len_r[n_letters(w)]


def misses(words, by_len_r, by_shape_r, letters):
    """{letter: chance that none of the words contains it}."""
    miss = dict.fromkeys(letters, 1.0)
    for w in words:
        if not letter_set(w):
            continue
        r = word_rate(w, by_len_r, by_shape_r)
        for c in letters:
            miss[c] *= 1 - r[c]
    return miss


def stacked_chances(words, by_len_r, by_shape_r, letters):
    """{letter: [each word's part of the puzzle's chance]}, words in order: the first word's
    rate, then P(not in any earlier word) * the next word's rate, and so on. The parts sum to
    1 - misses(...)[letter] (scene 03's bars, added 2026-11-05)."""
    out = {}
    for c in letters:
        parts, none_yet = [], 1.0
        for w in words:
            if not letter_set(w):
                continue
            r = word_rate(w, by_len_r, by_shape_r)[c]
            parts.append(none_yet * r)
            none_yet *= 1 - r
        out[c] = parts
    return out


def top_letters(answers, by_len, by_shape, letters):
    """Each puzzle's likeliest letter among `letters`, how many puzzles tied, and each
    puzzle's chance of holding that letter (1 - the product of its words' misses)."""
    by_len_r, by_shape_r = rates(by_len, letters), rates(by_shape, letters)
    out, n_ties, chance = [], 0, []
    for a in answers:
        miss = misses(answer_words(a) or [], by_len_r, by_shape_r, letters)
        best = min(miss.values())
        winners = [c for c in letters if miss[c] == best]
        n_ties += len(winners) > 1
        out.append(winners[0])
        chance.append(1 - best)
    return out, n_ties, chance


def shape_word_counts(all_words, s):
    """Counter of the words with apostrophe shape `s`."""
    return Counter(w for w in all_words if "'" in w and shape(w) == s)
