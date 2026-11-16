"""Per-category tables for notebooks/categories.ipynb. Pure functions over a table of
puzzles (one row per round, with `category` and `answer`), so the notebook decides which
puzzles go in.

Letters are A-Z only: apostrophes, hyphens, `&` and digits are not letters. A WORD is a
whitespace-separated piece of the answer with at least one letter, so `&` is not a word and
`SPIDER-MAN` is one word.
"""
from __future__ import annotations

import string
from collections import Counter

import pandas as pd

LETTERS = string.ascii_uppercase


def words(answer):
    return [w for w in str(answer).upper().split() if any(ch in LETTERS for ch in w)]


def first_letter(word):
    return next(ch for ch in word if ch in LETTERS)


def frequency(puzzles):
    """Every category by its number of puzzles, with its share of all of them."""
    f = (puzzles['category'].fillna('(no category)').value_counts().rename('puzzles').to_frame()
         .assign(share_pct=lambda t: (100 * t['puzzles'] / t['puzzles'].sum()).round(2)))
    f.index.name = 'category'
    return f


def same_letter(puzzles):
    """For each puzzle: the letter the most of its words start with (THE USER'S RULE,
    2026-11-16; a tie goes to the earlier letter and is flagged), how many words, how many
    start with it, and whether every word does."""
    rows = []
    for _, p in puzzles.iterrows():
        ws = words(p['answer'])
        if not ws:
            continue
        c = Counter(first_letter(w) for w in ws)
        top = max(c.values())
        winners = sorted(l for l, n in c.items() if n == top)
        rows.append({'episode_id': p['episode_id'], 'air_date': p['air_date'], 'answer': p['answer'],
                     'letter': winners[0], 'words': len(ws), 'matching': top,
                     'all_agree': top == len(ws), 'tie': len(winners) > 1})
    return pd.DataFrame(rows)


def letter_distribution(per_puzzle, column='letter'):
    d = per_puzzle[column].value_counts().rename('puzzles').to_frame()
    d['pct'] = (100 * d['puzzles'] / d['puzzles'].sum()).round(2)
    d.index.name = column
    return d


def letter_presence(answers):
    """Each letter's % of the given answers containing it, highest first (ties: earlier
    letter first)."""
    sets = pd.Series(list(answers)).map(lambda a: set(ch for ch in str(a).upper() if ch in LETTERS))
    pct = {l: 100 * sets.map(lambda s: l in s).mean() for l in LETTERS}
    return pd.Series(dict(sorted(pct.items(), key=lambda kv: (-kv[1], kv[0]))))


def top_letters(puzzles, n=5, min_puzzles=1):
    """Per category: its puzzles, then its `n` letters with the highest % of puzzles
    containing them (each cell `LETTER pct`; ties go to the earlier letter). Categories with
    fewer than `min_puzzles` puzzles are left out."""
    rows = {}
    p = puzzles.assign(category=puzzles['category'].fillna('(no category)'))
    for cat, g in p.groupby('category'):
        if len(g) < min_puzzles:
            continue
        ranked = list(letter_presence(g['answer']).items())[:n]
        rows[cat] = {'puzzles': len(g), **{k: f'{l} {v:.1f}' for k, (l, v) in enumerate(ranked, 1)}}
    t = pd.DataFrame.from_dict(rows, orient='index').sort_values('puzzles', ascending=False)
    t.index.name = 'category'
    return t
