#!/usr/bin/env python3
"""Bonus-round board reading and letter-set scoring, shared by `notebooks/bonus.ipynb` and the
`search` command below. One copy, so the notebook and the search cannot drift apart.

Every value here is computed from the LLM's bonus-round extraction (`load.load_bonus_rounds`):
its boards, picks, answers and outcomes. Rounds whose board after RSTLNE doesn't match the answer
word for word are dropped (`load_filtered`).

SCORING A LETTER SET (`build_letters` + `score_letters`): every puzzle gets the board it would show
after RSTLNE plus the letters; the seven pattern tables (whole words; 2/3/4-letter endings and
starts of words with at least `min_affix` letters; interior runs of the lengths in `ngram_sizes`)
are rebuilt from those boards; a pattern is
predictable when it has at least `min_appearances` appearances, its most common case is over
`share` of them, and it has a blank left. Interior runs are judged second: an occurrence wholly
inside a predictable word, start or ending is neither counted nor used (the TIN in -TING). A puzzle scores 0 if a predictable pattern on its board
is a different case; otherwise its share of letters filled in (RSTLNE, the letters, the predicted
cases) is looked up in the all-rounds bar graph (`all_rounds_bin_rate`), and that bar's % solved is
its win chance. Results: the plain average, and the EWMA over episodes at the end of the range.

KNOWN UPWARD BIASES, not handled: the same puzzles set the predictable patterns and are scored
(and a search picks its best from many such scores); predicted letters count as filled in, for a
deduction the contestants behind the bar graph were already making.

Usage:
    .venv/bin/python math/bonus_analysis.py search --out math/data/shared/bonus_search/run1 \\
        --min-appearances 100 --half-life 500 --min-affix-letters 6 --ngram-sizes 2 3 \\
        --vowels AIOU --consonants BCDFGHKMPVWY --sizes 3 4 \\
        --shares 0.5 0.55 0.6 0.65 0.7 0.75 0.8 0.85 0.9 0.95 1.0
    .venv/bin/python math/bonus_analysis.py leaders --run math/data/shared/bonus_search/run6
"""
import argparse
import json
import pathlib
import string
import sys
import time
from itertools import combinations

import pandas as pd

BASE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(BASE))

LETTERS = list(string.ascii_uppercase)
GIVEN = set('RSTLNE')
NORM = str.maketrans({'–': '-', '—': '-', '’': "'", '‘': "'"})
TRAIL = '?!.,:;"'
BIN_PCT = 5
# Marks where a word continues beyond a pattern: `T_–` a start, `–_ER` an ending, `–T_–` an interior
# run. An en dash, so it can't be confused with a hyphen inside a word (`S__-____`, SKY-HIGH).
DASH = '–'


# ---------------------------------------------------------------------------------------
# Reading boards and answers

def answer_words(answer):
    if not isinstance(answer, str):
        return None
    words = [w.strip(TRAIL) for w in answer.translate(NORM).upper().split()]
    return [w for w in words if w]


def board_words(board, answer):
    """The board's words, or None when its word breaks can't be told."""
    if not isinstance(board, str):
        return None
    board = board.translate(NORM)
    tokens = board.replace('/', ' / ').split()
    spaced = len(tokens) >= 3 and all(len(t) == 1 for t in tokens)
    if not spaced:
        words = board.replace('/', ' ').split()
    elif '/' in tokens:
        words = ''.join(tokens).split('/')
    else:
        awords = answer_words(answer)
        if awords is None or sum(len(w) for w in awords) != len(tokens):
            return None
        words, i = [], 0
        for w in awords:
            words.append(''.join(tokens[i:i + len(w)]))
            i += len(w)
    # A hyphenated word wrapped across a line prints as `S__- ____` (SKY-HIGH): one word.
    joined = []
    for w in words:
        if joined and (joined[-1].endswith('-') or w.startswith('-')):
            joined[-1] += w
        else:
            joined.append(w)
    words = [w.strip(TRAIL) for w in joined]
    return [w for w in words if w]


def fits(pattern, word):
    return len(pattern) == len(word) and all(p == '_' or p == w for p, w in zip(pattern, word))


def letter_count(pattern):
    return sum(c == '_' or c.isalpha() for c in pattern)


def filled_count(words):
    return sum(c.isalpha() for w in words for c in w)


def board_matches_answer(board, answer):
    """The board after RSTLNE and the answer agree word for word."""
    bw, aw = board_words(board, answer), answer_words(answer)
    return (bw is not None and aw is not None and len(bw) == len(aw)
            and all(fits(p, w) for p, w in zip(bw, aw)))


def after_board_ok(before, after, answer):
    """The board after the contestant's letters fits the answer and keeps every letter shown before."""
    bw, aw, ans = board_words(before, answer), board_words(after, answer), answer_words(answer)
    if aw is None or len(aw) != len(ans) or not all(fits(p, w) for p, w in zip(aw, ans)):
        return False
    return all(x == '_' or x == y for p0, p1 in zip(bw, aw) for x, y in zip(p0, p1))


# ---------------------------------------------------------------------------------------
# Selecting rounds

def load_filtered():
    """(bonus rounds whose board after RSTLNE matches the answer word for word, number dropped)."""
    from load import load_bonus_rounds
    bonus = load_bonus_rounds()
    matches = [board_matches_answer(b, a) for b, a in zip(bonus['board_before'], bonus['answer'])]
    return bonus[matches], len(bonus) - sum(matches)


def in_date_range(df, start=None, end=None):
    if start is None and end is None:
        return df
    undated = df['air_date'].isna().sum()
    keep = df['air_date'].notna()
    if start is not None:
        keep &= df['air_date'] >= pd.Timestamp(start)
    if end is not None:
        keep &= df['air_date'] <= pd.Timestamp(end)
    print(f'{undated} round(s) with no air date left out by the date filter')
    return df[keep]


def last_years(df, years):
    """The rounds with an air date in the last `years` years, up to the latest one."""
    df = df[df['air_date'].notna()]
    return df[df['air_date'] > df['air_date'].max() - pd.DateOffset(years=years)]


def success_by_category(df, start=None, end=None, min_rounds=1):
    """The success rate by category (the bonus notebook's table, moved here 2026-11-10 for
    scene 14): over `df`'s rounds in the date range with a recorded outcome, each category's
    rounds, wins, losses, success % and answer lengths, the categories with fewer than
    `min_rounds` rounds hidden, sorted by success % then rounds, highest first."""
    df = in_date_range(df, start, end)

    no_outcome = df['outcome'].isna().sum()
    df = df[df['outcome'].notna()]
    print(f'{no_outcome} round(s) with no outcome recorded left out')

    df = df.assign(category=df['category'].fillna('(no category)'),
                   letters=df['answer'].map(lambda a: sum(ch.isalpha() for ch in str(a))),
                   words=df['answer'].map(lambda a: sum(any(ch.isalpha() for ch in w)
                                                        for w in answer_words(str(a)) or [])))
    table = (df.groupby('category')
               .agg(rounds=('outcome', 'size'), wins=('outcome', lambda s: (s == 'bonus_win').sum()),
                    avg_letters=('letters', 'mean'), avg_words=('words', 'mean'),
                    sum_letters=('letters', 'sum'), sum_words=('words', 'sum'))
               .assign(losses=lambda t: t['rounds'] - t['wins'])
               .assign(success_pct=lambda t: (100 * t['wins'] / t['rounds']).round(1))
               .assign(avg_word_length=lambda t: (t['sum_letters'] / t['sum_words']).round(2))
               .assign(avg_letters=lambda t: t['avg_letters'].round(1), avg_words=lambda t: t['avg_words'].round(2)))
    table = table[['rounds', 'wins', 'losses', 'success_pct', 'avg_letters', 'avg_words', 'avg_word_length']]

    total = table[['rounds', 'wins', 'losses']].sum()
    dates = df['air_date'].dropna()
    span = f'{dates.min():%Y-%m-%d} to {dates.max():%Y-%m-%d}' if len(dates) else 'no dates'
    print(f"{total['rounds']:,} rounds, {span}: {total['wins']:,} wins / {total['rounds']:,} "
          f"= {total['wins'] / total['rounds']:.1%}; {df['letters'].mean():.1f} letters and {df['words'].mean():.2f} words on average, "
          f"{df['letters'].sum() / df['words'].sum():.2f} letters a word")

    hidden = table[table['rounds'] < min_rounds]
    if len(hidden):
        print(f"{len(hidden)} categor{'y' if len(hidden) == 1 else 'ies'} "
              f"({hidden['rounds'].sum():,} rounds) under {min_rounds} rounds hidden")
    return (table[table['rounds'] >= min_rounds]
            .sort_values(['success_pct', 'rounds'], ascending=[False, False]))


def category_rounds(df, start=None, end=None, min_rounds=1, include_none=False):
    """The table's rounds, one per row, with `won` (1 or 0): a recorded outcome, in the date range,
    in a category with at least `min_rounds` rounds. (The bonus notebook's, moved here
    2026-11-10 with `adjusted_odds`.)"""
    df = in_date_range(df, start, end)
    df = df[df['outcome'].notna()]
    df = df.assign(category=df['category'].fillna('(no category)'),
                   won=(df['outcome'] == 'bonus_win').astype(int))
    counts = df['category'].value_counts()
    keep = counts[counts >= min_rounds].index
    if not include_none:
        keep = keep.drop('(no category)', errors='ignore')
    return df[df['category'].isin(keep)]


def varying_seasons(df):
    """df without the seasons where every round had the same outcome: within a season they carry
    no information about the categories, and they keep the regression from converging."""
    rate = df.groupby('season')['won'].transform('mean')
    keep = (rate > 0) & (rate < 1)
    return df[keep], int((~keep).sum()), int(df.loc[~keep, 'season'].nunique())


ONE_OUTCOME = '(categories with one outcome only)'


def adjusted_odds(df, start=None, end=None, min_rounds=1, include_none=False):
    """Each category against the OVERALL average (the bonus notebook's significance cell, moved
    here 2026-11-10 for scene 14): every bonus round in the date range, whatever its category.
    The model is refitted on all rounds with EVERY category its own term, so `min_rounds` and
    `include_none` only pick the rows shown and never change the fit. A category whose rounds all
    had the same outcome cannot be estimated, so those are pooled as one group. Each category is
    compared with the rounds-weighted average over all of them, within seasons.

    Returns (table with rounds, odds ratio, CI low, CI high, p by category; a dict of what the
    notebook prints about the fit)."""
    import numpy as np
    import statsmodels.formula.api as smf
    from scipy.stats import norm

    shown_rounds = category_rounds(df, start, end, min_rounds, include_none)
    ref = shown_rounds['category'].value_counts().index[0]
    everything = category_rounds(df, start, end, 1, True)
    shown = sorted(set(shown_rounds['category']))
    cat_rate = everything.groupby('category')['won'].transform('mean')
    ev, n_flat, s_flat = varying_seasons(everything.assign(
        group=np.where((cat_rate > 0) & (cat_rate < 1), everything['category'], ONE_OUTCOME),
        season=everything['season'].astype(int).astype(str)))
    fit_all = smf.logit(f"won ~ C(season) + C(group, Treatment('{ref}'))", ev).fit(disp=False, maxiter=500)
    terms = [t for t in fit_all.params.index if t.startswith('C(group')]
    name = {t: t.split('[T.')[1][:-1] for t in terms}
    share = ev['group'].value_counts(normalize=True)
    w = np.array([share[name[t]] for t in terms])
    beta, cov = fit_all.params[terms].to_numpy(), fit_all.cov_params().loc[terms, terms].to_numpy()
    rows = []
    for c in shown:
        contrast = np.array([1.0 if name[t] == c else 0.0 for t in terms]) - w
        effect, se = contrast @ beta, np.sqrt(contrast @ cov @ contrast)
        rows.append({'category': c, 'rounds': int((ev['group'] == c).sum()),
                     'odds ratio': np.exp(effect), 'CI low': np.exp(effect - 1.96 * se),
                     'CI high': np.exp(effect + 1.96 * se), 'p': 2 * norm.sf(abs(effect / se))})
    info = {'rounds': len(ev), 'categories': ev['category'].nunique(), 'shown': len(shown),
            'pooled': int((ev['group'] == ONE_OUTCOME).sum()),
            'converged': fit_all.mle_retvals['converged'], 'flat_rounds': n_flat, 'flat_seasons': s_flat}
    return pd.DataFrame(rows).set_index('category'), info


def win_rate_by_year(df):
    """The % of bonus rounds solved each calendar year of air date (the bonus notebook's chart,
    moved here 2026-11-10): over `df`'s rounds with an outcome and an air date, a frame of `mean`
    (the share solved) and `size` (the rounds) by year, and how many rounds had no air date."""
    df = df[df['outcome'].notna()]
    undated = int(df['air_date'].isna().sum())
    df = df[df['air_date'].notna()]
    by_year = (df.assign(won=df['outcome'] == 'bonus_win')
                 .groupby(df['air_date'].dt.year)['won'].agg(['mean', 'size']))
    return by_year, undated


def moving_win_rate(by_year, years):
    """`win_rate_by_year`'s rates as a trailing `years`-year moving average, the rounds of every
    year in a window pooled; by the window's last year, from the first full window."""
    wins = (by_year['mean'] * by_year['size']).rolling(years).sum()
    rounds = by_year['size'].rolling(years).sum()
    return (100 * wins / rounds).dropna()


def window_shares(dates, items, window, weights=None):
    """For each trailing `window`-year window of air years, every item's count over the window as
    a % of the window's rounds (or, with `weights`, of its total weight): {last year: Series}.
    `dates` and `items` are one entry per round, its air date and the items it counts for (a list).
    (The bonus notebook's `rolling_top`, its counting moved here 2026-11-10.)"""
    dates = pd.to_datetime(pd.Series(list(dates)))
    years = list(dates.dt.year)
    d = pd.DataFrame({'year': years, 'items': list(items)}).explode('items')
    weights = pd.Series([1] * len(years) if weights is None else list(weights), dtype=float)
    n_rounds = weights.groupby(years).sum()
    share = {}
    for y in range(min(years) + window - 1, max(years) + 1):
        inside = d[(d['year'] > y - window) & (d['year'] <= y)]
        n = n_rounds[(n_rounds.index > y - window) & (n_rounds.index <= y)].sum()
        share[y] = 100 * inside['items'].value_counts() / n
    return share


VOWEL_SET = set('AEIOU')
# the letters a contestant can choose: all but R, S, T, L, N and E
PICK_CONSONANTS = [l for l in LETTERS if l not in VOWEL_SET and l not in 'RSTLN']
PICK_VOWELS = [l for l in 'AIOU']


def base_pick(picks, wild):
    """(consonants, vowel) of a round's own pick, the named Wild Card letter taken out, or why not.
    (The bonus notebook's, moved here 2026-11-10 for scene 15.)"""
    if not isinstance(picks, list) or not picks:
        return None, 'no letters recorded'
    letters_ = list(picks)
    if isinstance(wild, str):
        if wild not in letters_:
            return None, 'the Wild Card letter is not among the letters recorded'
        letters_.remove(wild)
    cons = sorted(l for l in letters_ if l not in VOWEL_SET)
    vowels = [l for l in letters_ if l in VOWEL_SET]
    if len(cons) == 3 and len(vowels) == 1 and len(set(cons)) == 3:
        return (cons, vowels[0]), None
    if len(letters_) == 5 and not isinstance(wild, str):
        return None, 'a fifth letter with no Wild Card letter named'
    return None, f'{len(cons)} consonants and {len(vowels)} vowels after the Wild Card'


def answer_letters(answer):
    """Every letter of `answer`, repeats included, in order. (The bonus notebook's letters in the
    answers, moved here 2026-11-10 for scene 15.)"""
    return [ch for ch in str(answer).upper() if ch in LETTERS]


def bonus_win_and_prize(bonus, years):
    """What a dollar's change in the chance of winning the game is worth in the bonus round
    (the regular-play notebook's first-consonant section, moved here 2026-11-03 for the Wild
    Card model): over the last `years` years of `bonus` (`load_filtered`'s rounds), the win rate
    over rounds with an outcome and the average prize won or not, rounds with no figure and
    the $1,000,000 (only a Million Dollar Wedge holder can win it) left out."""
    rounds = last_years(bonus, years)
    with_outcome = rounds[rounds['outcome'].notna()]
    figures = rounds['prize_figure'].dropna()
    return {'rounds': rounds, 'with_outcome': with_outcome, 'figures': figures,
            'p_win': (with_outcome['outcome'] == 'bonus_win').mean(),
            'prize': figures[figures < 1_000_000].mean()}


def wild_card_bonus_ev(bonus, search, years):
    """What a Wild Card is worth to a player who reaches the bonus round holding it (the bonus
    notebook's section, moved here 2026-11-03): the search run's (`search`, its results.csv)
    best final EWMA with 4 consonants less its best with 3, as a fraction, times the average
    prize over the last `years` years of `bonus` (`load_filtered`'s rounds), won or not, the
    $1,000,000 counted at $1,000,000 and rounds with no figure left out."""
    best = {k: search[search['consonants'] == k].nlargest(1, 'final EWMA %').iloc[0] for k in (3, 4)}
    gain = (best[4]['final EWMA %'] - best[3]['final EWMA %']) / 100
    rounds = last_years(bonus, years)
    values = rounds.loc[rounds['prize_figure'].notna(), 'prize_figure']
    return {'best': best, 'gain': gain, 'rounds': rounds, 'values': values,
            'prize': values.mean(), 'ev': gain * values.mean()}


def board_stats(df, board_col):
    """Per round: total letters, letters filled in on `board_col`, and whether it was solved."""
    rows = []
    for board, answer, outcome in zip(df[board_col], df['answer'], df['outcome']):
        bw = board_words(board, answer)
        rows.append((sum(letter_count(w) for w in bw), filled_count(bw), outcome == 'bonus_win'))
    return pd.DataFrame(rows, columns=['total letters', 'letters filled in', 'solved'],
                        index=df.index)


def after_letters_rounds(bonus, start=None, end=None):
    """Rounds in range with an outcome whose board after the contestant's letters agrees with the
    answer: the rounds behind the after-letters tables and the bar graph."""
    df = in_date_range(bonus, start, end)
    no_outcome = int(df['outcome'].isna().sum())
    df = df[df['outcome'].notna()]
    print(f'{no_outcome} round(s) with no outcome recorded left out')
    ok = [after_board_ok(b, a, ans)
          for b, a, ans in zip(df['board_before'], df['board_after'], df['answer'])]
    return df, df[ok]


def share_bin(filled, total, bin_pct=BIN_PCT):
    """The 5%-wide bin of filled/total, a fully revealed puzzle in the last one."""
    return min(int(100 * filled / total // bin_pct), 100 // bin_pct - 1)


def all_rounds_bin_rate(bonus, start=None, end=None, bin_pct=BIN_PCT):
    """% solved (as a fraction) per bin of letters showing after the contestant's letters."""
    _, after_df = after_letters_rounds(bonus, start, end)
    stats = board_stats(after_df, 'board_after')
    b = [share_bin(f, t, bin_pct) for f, t in zip(stats['letters filled in'], stats['total letters'])]
    return stats.groupby(pd.Series(b, index=stats.index))['solved'].mean()


def eval_puzzles(bonus, start=None, end=None):
    """(dated puzzles in range in air-date order, their (board pattern, answer word) pairs,
    number undated left out)."""
    df = in_date_range(bonus, start, end)
    undated = int(df['air_date'].isna().sum())
    df = df[df['air_date'].notna()].sort_values(['air_date', 'episode_id'])
    words = [list(zip(board_words(b, a), answer_words(a)))
             for b, a in zip(df['board_before'], df['answer'])]
    return df, words, undated


# ---------------------------------------------------------------------------------------
# Scoring a letter set

def after_guess(pattern, word, guess):
    """The pattern once the guessed letters are also on the board."""
    return ''.join(w if (p != '_' or w in guess) else '_' for p, w in zip(pattern, word))


def segments(pattern, word, min_affix, ngram_sizes=()):
    """(kind, n, key, actual, positions) for every pattern a word carries: the whole word; its 2-,
    3- and 4-letter endings and starts if it has at least `min_affix` letters; and, for each n in
    `ngram_sizes`, every run of n characters touching neither its first nor its last character."""
    out = [('whole', 0, pattern, word, range(len(word)))]
    if letter_count(pattern) >= min_affix:
        for n in (2, 3, 4):
            out.append(('end', n, DASH + pattern[-n:], word[-n:], range(len(word) - n, len(word))))
            out.append(('start', n, pattern[:n] + DASH, word[:n], range(n)))
    for n in ngram_sizes:
        for i in range(1, len(word) - n):
            out.append(('interior', n, DASH + pattern[i:i + n] + DASH, word[i:i + n],
                        range(i, i + n)))
    return out


def table_name(kind, n, min_affix):
    """The display name of a pattern table."""
    if kind == 'whole':
        return 'Whole words'
    if kind == 'interior':
        return f'{n}-letter interior runs (words of {n + 2}+ characters)'
    return f"{n}-letter {'endings' if kind == 'end' else 'starts'} (words of {min_affix}+ letters)"


def segments_with_containers(pattern, word, min_affix, ngram_sizes=()):
    """`segments`, each with the set of ((kind, n), key) whole-word/start/ending segments of the same
    word that wholly contain it (only interior runs get any). An interior run inside a PREDICTABLE
    word, start or ending is not counted or used: it is part of that pattern, not a pattern of its
    own (the TIN in -TING), while other instances of the same run still count."""
    segs = segments(pattern, word, min_affix, ngram_sizes)
    outer = [((kind, n), key, set(pos)) for kind, n, key, _, pos in segs if kind != 'interior']
    out = []
    for kind, n, key, actual, pos in segs:
        if kind == 'interior':
            inside = frozenset((kn, k2) for kn, k2, p2 in outer if set(pos) <= p2)
        else:
            inside = frozenset()
        out.append((kind, n, key, actual, pos, inside))
    return out


def predictable_cases(counts, min_appearances, dominant_share):
    """{((kind, n), key): case} for every pattern with at least `min_appearances` appearances whose
    most common case is over `dominant_share` of them and which still has a blank; plus listing rows."""
    predicted, rows = {}, []
    for kind_n, by_key in counts.items():
        for key, by_case in by_key.items():
            total = sum(by_case.values())
            case, n_case = min(by_case.items(), key=lambda kv: (-kv[1], kv[0]))
            if '_' in key and total >= min_appearances and n_case > dominant_share * total:
                predicted[(kind_n, key)] = case
                rows.append((kind_n[0], kind_n[1], key, case, n_case, total))
    return predicted, rows


def build_letters(letters, puzzle_words, min_affix, ngram_sizes=()):
    """Every puzzle's board after RSTLNE plus `letters`, with each word's segments, the counts of the
    whole-word/start/ending tables, and every interior-run occurrence (counted later, per threshold,
    because which ones count depends on which words, starts and endings are predictable)."""
    guess = set(letters.upper()) - {' '}
    bad = guess & GIVEN or {c for c in guess if c not in LETTERS}
    if bad:
        raise ValueError(f'{letters!r}: {"".join(sorted(bad))} not allowed (RSTLNE are given)')
    boards, counts, interior = [], {}, []
    for words in puzzle_words:
        puzzle = []
        for p, w in words:
            p = after_guess(p, w, guess)
            segs = segments_with_containers(p, w, min_affix, ngram_sizes)
            for kind, n, key, actual, _, inside in segs:
                if kind == 'interior':
                    interior.append(((kind, n), key, actual, inside))
                else:
                    by_key = counts.setdefault((kind, n), {}).setdefault(key, {})
                    by_key[actual] = by_key.get(actual, 0) + 1
            puzzle.append((p, w, segs))
        boards.append(puzzle)
    return {'boards': boards, 'counts': counts, 'interior': interior}


def _predicted(built, min_appearances, dominant_share):
    """(predicted cases, listing rows, outer predictable patterns, interior-run counts) for one
    letter set at one pair of thresholds: the counting `score_letters` and `pattern_table` share."""
    predicted_case, listing = predictable_cases(built['counts'], min_appearances, dominant_share)
    outer = set(predicted_case)
    interior_counts = {}
    for kind_n, key, actual, inside in built['interior']:
        if inside & outer:
            continue
        by_key = interior_counts.setdefault(kind_n, {}).setdefault(key, {})
        by_key[actual] = by_key.get(actual, 0) + 1
    more, more_rows = predictable_cases(interior_counts, min_appearances, dominant_share)
    predicted_case.update(more)
    listing += more_rows
    return predicted_case, listing, outer, interior_counts


def pattern_table(built, min_appearances, dominant_share):
    """Every pattern on the boards `build_letters` built with at least `min_appearances`
    appearances, counted exactly as `score_letters` counts them (an interior run inside a
    predictable word, start or ending left out): kind, n, pattern, its cases as [(case, count)]
    most common first, appearances, and whether it is predictable at `dominant_share`.
    (Added 2026-11-10 for scene 16: the patterns with no single likely case.)"""
    predicted_case, _, _, interior_counts = _predicted(built, min_appearances, dominant_share)
    rows = []
    for counts in (built['counts'], interior_counts):
        for (kind, n), by_key in counts.items():
            for key, by_case in by_key.items():
                total = sum(by_case.values())
                if total < min_appearances:
                    continue
                cases = sorted(by_case.items(), key=lambda kv: (-kv[1], kv[0]))
                rows.append((kind, n, key, cases, total, ((kind, n), key) in predicted_case))
    return pd.DataFrame(rows, columns=['kind', 'n', 'pattern', 'cases', 'appearances',
                                       'predictable'])


def word_predictions(pattern, word, predicted_case, outer, min_affix, ngram_sizes=()):
    """{position: predicted letter} for one word on the board (`pattern`), from the predictable
    patterns `_predicted` returns, read exactly as `score_letters` reads them (an interior run
    inside a predictable word, start or ending skipped), whether or not the prediction is right:
    a wrong one predicts letters the word does not have. (Added 2026-11-10 for scene 16d.)"""
    out = {}
    for kind, n, key, actual, positions, inside in segments_with_containers(
            pattern, word, min_affix, ngram_sizes):
        if inside & outer:
            continue
        case = predicted_case.get(((kind, n), key))
        if case is None:
            continue
        for pos, ch in zip(positions, case):
            if pattern[pos] == '_':
                out[pos] = ch
    return out


def score_letters(letters, built, min_appearances, dominant_share, bin_rate, half_life,
                  bin_pct=BIN_PCT, series=False):
    """(summary, predictable patterns) for one letter set at one pair of thresholds; with
    `series`, also the per-puzzle EWMA (NaN for the first half-life), in puzzle order."""
    predicted_case, listing, outer, _ = _predicted(built, min_appearances, dominant_share)

    wins, zeros = [], 0
    for puzzle in built['boards']:
        filled = letters_total = 0
        wrong = False
        for p, w, segs in puzzle:
            predicted = set()
            for kind, n, key, actual, positions, inside in segs:
                if inside & outer:
                    continue                       # part of a predictable word, start or ending
                case = predicted_case.get(((kind, n), key))
                if case is None:
                    continue
                if actual != case:
                    wrong = True
                    break
                predicted |= set(positions)
            if wrong:
                break
            for i, ch in enumerate(w):
                if ch.isalpha():
                    letters_total += 1
                    filled += p[i] != '_' or i in predicted
        if wrong:
            zeros += 1
            wins.append(0.0)
        else:
            wins.append(bin_rate.get(share_bin(filled, letters_total, bin_pct), float('nan')))
    wins = pd.Series(wins)
    ewma_all = wins.ewm(halflife=half_life, min_periods=max(1, int(half_life)),
                        ignore_na=True).mean()
    ewma = ewma_all.dropna()
    listing = pd.DataFrame(listing, columns=['kind', 'n', 'pattern', 'case', 'case count',
                                             'appearances'])
    listing['case %'] = (100 * listing['case count'] / listing['appearances']).round(1)
    listing = listing.sort_values(['case %', 'appearances'], ascending=False).reset_index(drop=True)
    summary = {'letters': letters,
               'final EWMA %': round(100 * ewma.iloc[-1], 2) if len(ewma) else float('nan'),
               'win %': round(100 * wins.mean(), 2), 'puzzles': int(wins.notna().sum()),
               'scored 0': zeros, 'empty bin': int(wins.isna().sum()),
               'predictable patterns': len(listing)}
    if series:
        return summary, listing, ewma_all
    return summary, listing


# ---------------------------------------------------------------------------------------
# The search

SEARCH_SETTINGS = ('start', 'end', 'min_appearances', 'half_life', 'min_affix_letters',
                   'ngram_sizes', 'vowels', 'consonants', 'sizes', 'shares')


def search(out, start, end, min_appearances, half_life, min_affix_letters, ngram_sizes, vowels,
           consonants, sizes, shares, leaders_local=None):
    """With `leaders_local`, also the leader over time in the same pass (`leaders`' output,
    its checkpoint in `leaders_local`), so the grid is scored once.

    Every vowel + every `size` consonants, at every share threshold. Writes `results.csv` (one
    row per letter set and threshold, saved after each letter set) and `meta.json` into `out`, and
    prints each new best by final EWMA, per number of consonants, also to `bests.txt`. Resumes a
    run whose settings match; refuses one whose settings differ."""
    out = pathlib.Path(out)
    out.mkdir(parents=True, exist_ok=True)
    settings = dict(start=start, end=end, min_appearances=min_appearances, half_life=half_life,
                    min_affix_letters=min_affix_letters, ngram_sizes=list(ngram_sizes),
                    vowels=vowels, consonants=consonants,
                    sizes=list(sizes), shares=list(shares))
    meta_path, results_path, bests_path = out / 'meta.json', out / 'results.csv', out / 'bests.txt'
    if meta_path.exists():
        old = json.loads(meta_path.read_text())
        old.setdefault('ngram_sizes', [])          # runs from before interior runs existed
        if {k: old.get(k) for k in SEARCH_SETTINGS} != settings:
            sys.exit(f'{out} holds a run with different settings ({meta_path}); use a new --out')

    bonus, dropped = load_filtered()
    bin_rate = all_rounds_bin_rate(bonus, start, end)
    eval_df, puzzle_words, undated = eval_puzzles(bonus, start, end)
    meta = dict(settings, puzzles=len(eval_df), undated_left_out=undated,
                dropped_board_mismatch=dropped,
                first_air_date=f"{eval_df['air_date'].min():%Y-%m-%d}",
                last_air_date=f"{eval_df['air_date'].max():%Y-%m-%d}")
    meta_path.write_text(json.dumps(meta, indent=1))

    done = set()
    best = {}
    if results_path.exists():
        prev = pd.read_csv(results_path)
        done = set(prev['letters'])
        for k, grp in prev.groupby('consonants'):
            top = grp.loc[grp['final EWMA %'].idxmax()]
            best[k] = (top['final EWMA %'], top['letters'], top['threshold'])

    letter_sets = [(k, v + ''.join(cs)) for k in sizes for v in vowels
                   for cs in combinations(consonants, k)]
    todo = [(k, s) for k, s in letter_sets if s not in done]
    track = None
    if leaders_local is not None:
        track = _Leaders(vowels, consonants, sizes, shares, eval_df,
                         pathlib.Path(leaders_local) / f'{out.name}_leaders.npz')
        if sum(track.done.values()) != len(done):
            sys.exit(f'{len(done):,} letter sets in results.csv but {sum(track.done.values()):,} '
                     f'in the leaders checkpoint: they must resume together')
        index = {s: track.grid[k].index(s) for k, s in letter_sets}
    print(f'{len(eval_df):,} puzzles ({undated} undated and {dropped} with a mismatched board left out); '
          f'{len(letter_sets):,} letter sets x {len(shares)} thresholds = '
          f'{len(letter_sets) * len(shares):,} evaluations; {len(done):,} letter sets already done')

    started = time.time()
    with bests_path.open('a') as bests:
        for i, (k, letters) in enumerate(todo, start=1):
            built = build_letters(letters, puzzle_words, min_affix_letters, ngram_sizes)
            rows = []
            for j, share in enumerate(shares):
                if track is None:
                    summary, listing = score_letters(letters, built, min_appearances, share,
                                                     bin_rate, half_life)
                else:
                    summary, listing, ewma = score_letters(letters, built, min_appearances,
                                                           share, bin_rate, half_life,
                                                           series=True)
                    track.update(k, index[letters], j, ewma)
                summary.update(consonants=k, threshold=share)
                rows.append(summary)
                if summary['final EWMA %'] > best.get(k, (float('-inf'),))[0]:
                    best[k] = (summary['final EWMA %'], letters, share)
                    text = (f"\nNew best with {k} consonants: {letters} at threshold {share:g}: "
                            f"final EWMA {summary['final EWMA %']:.2f}%, win {summary['win %']:.2f}%, "
                            f"{summary['scored 0']} scored 0, "
                            f"{summary['predictable patterns']} predictable patterns\n"
                            + (listing.to_string() + '\n' if len(listing) else ''))
                    print(text, end='', flush=True)
                    bests.write(text)
                    bests.flush()
            pd.DataFrame(rows).to_csv(results_path, mode='a', index=False,
                                      header=not results_path.exists())
            if track is not None:                # after results.csv, so a stop between the two
                track.finish_set(k, index[letters])   # shows as a mismatch on resume
            if i % 100 == 0 or i == len(todo):
                elapsed = time.time() - started
                print(f'... {len(done) + i:,} of {len(letter_sets):,} letter sets, '
                      f'{elapsed / 60:.1f} min, about {elapsed / i * (len(todo) - i) / 60:.1f} min left',
                      flush=True)
    print(f'\nDone. Results in {results_path}; new bests in {bests_path}')
    if track is not None:
        track.write(out, pd.read_csv(results_path))


def leaders(run, local, limit=None):
    """The search run's leader over time: at each puzzle, the (letter set, threshold) of the run's
    grid with the highest EWMA so far, per number of consonants, scored exactly as `search` scores
    them (its `meta.json` settings; the pattern tables come from all its puzzles, as the final EWMA's
    do). A tie keeps the first in the search's own order, as `results.csv`'s nlargest does.

    Writes `leaders.csv` (one row per puzzle and number of consonants) and `leader_runs.csv` (one row
    per run of the same letter set: letters, first, last, puzzles) into `run`, only once the last
    leader of each size is the run's top by final EWMA in `results.csv`. Resumable: a checkpoint in
    `local` is saved after each letter set. `limit` scores only the first N letter sets per size, a
    smoke test that writes into `local` instead of `run`. (Added 2026-11-10 for scene 16.)"""
    run, local = pathlib.Path(run), pathlib.Path(local)
    meta = json.loads((run / 'meta.json').read_text())
    meta.setdefault('ngram_sizes', [])
    local.mkdir(parents=True, exist_ok=True)
    tag = run.name + ('_leaders' if limit is None else f'_leaders_limit{limit}')

    bonus, _ = load_filtered()
    bin_rate = all_rounds_bin_rate(bonus, meta['start'], meta['end'])
    eval_df, puzzle_words, _ = eval_puzzles(bonus, meta['start'], meta['end'])
    if len(eval_df) != meta['puzzles']:
        sys.exit(f"{len(eval_df):,} puzzles now against the run's {meta['puzzles']:,}: the data "
                 f'changed since the run, so its scores cannot be reproduced')
    track = _Leaders(meta['vowels'], meta['consonants'], meta['sizes'], meta['shares'],
                     eval_df, local / f'{tag}.npz', limit)
    total = sum(len(s) for s in track.grid.values())
    started, count = time.time(), sum(track.done.values())
    for k in track.sizes:
        for i in range(track.done[k], len(track.grid[k])):
            letters = track.grid[k][i]
            built = build_letters(letters, puzzle_words, meta['min_affix_letters'],
                                  meta['ngram_sizes'])
            for j, share in enumerate(track.shares):
                _, _, ewma = score_letters(letters, built, meta['min_appearances'], share,
                                           bin_rate, meta['half_life'], series=True)
                track.update(k, i, j, ewma)
            track.finish_set(k, i)
            count += 1
            if count % 50 == 0 or count == total:
                elapsed = time.time() - started
                print(f'... {count:,} of {total:,} letter sets, {elapsed / 60:.1f} min', flush=True)
    track.write(run if limit is None else local / tag, pd.read_csv(run / 'results.csv'))


class _Leaders:
    """The leader over time, tracked as letter sets are scored (by `leaders`, and by `search`
    with `--leaders`): per number of consonants, at each puzzle, the highest EWMA so far and
    which (set, threshold) holds it. A tie keeps the first scored. Checkpointed to `ckpt` after
    each letter set, so a stopped run resumes."""

    def __init__(self, vowels, consonants, sizes, shares, eval_df, ckpt, limit=None):
        import numpy as np
        self.np, self.sizes, self.shares, self.eval_df = np, list(sizes), list(shares), eval_df
        self.ckpt = pathlib.Path(ckpt)
        self.grid = {k: [v + ''.join(cs) for v in vowels for cs in combinations(consonants, k)]
                     for k in self.sizes}
        if limit is not None:
            self.grid = {k: sets[:limit] for k, sets in self.grid.items()}
        n = len(eval_df)
        self.best = {k: np.full(n, -np.inf) for k in self.sizes}
        self.label = {k: np.full(n, -1, dtype=np.int64) for k in self.sizes}  # grid[k] x shares
        self.done = {k: 0 for k in self.sizes}
        if self.ckpt.exists():
            z = np.load(self.ckpt)
            for k in self.sizes:
                self.best[k], self.label[k] = z[f'best{k}'], z[f'label{k}']
                self.done[k] = int(z[f'done{k}'])
            print(f'leaders resuming from {self.ckpt}: ' + ', '.join(
                f'{self.done[k]:,} of {len(self.grid[k]):,} sets with {k} consonants'
                for k in self.sizes))

    def update(self, k, i, j, ewma):
        e = ewma.to_numpy()
        better = e > self.best[k]                # NaN compares False: never a leader
        self.best[k][better] = e[better]
        self.label[k][better] = i * len(self.shares) + j

    def finish_set(self, k, i):
        self.done[k] = i + 1
        self.ckpt.parent.mkdir(parents=True, exist_ok=True)
        self.np.savez(self.ckpt, **{f'{p}{kk}': v for kk in self.sizes
                                    for p, v in (('best', self.best[kk]),
                                                 ('label', self.label[kk]))},
                      **{f'done{kk}': self.done[kk] for kk in self.sizes})

    def write(self, out, search_rows):
        """leaders.csv and leader_runs.csv into `out`, only once the last leader of each size
        is `search_rows`' (results.csv's) top by final EWMA (the known-positive)."""
        eval_df, n = self.eval_df, len(self.eval_df)
        rows = []
        for k in self.sizes:
            for p in range(n):
                if self.label[k][p] < 0:
                    continue
                i, j = divmod(int(self.label[k][p]), len(self.shares))
                rows.append({'air_date': f"{eval_df['air_date'].iloc[p]:%Y-%m-%d}",
                             'episode_id': eval_df['episode_id'].iloc[p], 'consonants': k,
                             'letters': self.grid[k][i], 'threshold': self.shares[j],
                             'EWMA %': round(100 * self.best[k][p], 2)})
        per_puzzle = pd.DataFrame(rows)
        for k in self.sizes:
            last = per_puzzle[per_puzzle['consonants'] == k].iloc[-1]
            pool = search_rows[(search_rows['consonants'] == k)
                               & search_rows['letters'].isin(self.grid[k])]
            # results.csv rounds to 2 dp, so several rows can share its top value; the leader,
            # judged unrounded, must be one of them (run7: OCDP @ 0.65 44.3261 and OBDP @ 0.8
            # 44.3255 both read 44.33, OBDP first)
            top_value = round(float(pool['final EWMA %'].max()), 2)
            tied = pool[pool['final EWMA %'].round(2) == top_value]
            names = [f"{r.letters} @ {r.threshold:g}" for r in tied.itertuples()]
            print(f"{k} consonants: last leader {last['letters']} @ {last['threshold']:g} "
                  f"{last['EWMA %']:.2f}%; results.csv top {top_value:.2f}%: {', '.join(names)}")
            hit = ((tied['letters'] == last['letters'])
                   & (tied['threshold'].astype(float) == float(last['threshold']))).any()
            if last['EWMA %'] != top_value or not hit:
                sys.exit('the last leader is not the run\'s top by final EWMA: nothing written')
        runs = []
        for k in self.sizes:
            d = per_puzzle[per_puzzle['consonants'] == k]
            block = (d['letters'] != d['letters'].shift()).cumsum()
            runs.append(d.groupby(block).agg(consonants=('consonants', 'first'),
                                             letters=('letters', 'first'),
                                             first=('air_date', 'min'),
                                             last=('air_date', 'max'),
                                             puzzles=('letters', 'size')))
        runs = pd.concat(runs, ignore_index=True)
        out = pathlib.Path(out)
        out.mkdir(parents=True, exist_ok=True)
        per_puzzle.to_csv(out / 'leaders.csv', index=False)
        runs.to_csv(out / 'leader_runs.csv', index=False)
        print(f"\nDone. {out / 'leaders.csv'} and {out / 'leader_runs.csv'}; the last runs:")
        for k in self.sizes:
            print(runs[runs['consonants'] == k].tail(8).to_string(index=False))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest='cmd', required=True)
    s = sub.add_parser('search', help='score every vowel + 3/4 consonants at every share threshold')
    s.add_argument('--out', required=True, help='run directory (results.csv, meta.json, bests.txt)')
    s.add_argument('--start', default=None, help='first air date, YYYY-MM-DD (default: all)')
    s.add_argument('--end', default=None, help='last air date, YYYY-MM-DD (default: all)')
    s.add_argument('--min-appearances', type=int, required=True)
    s.add_argument('--half-life', type=float, required=True, help='EWMA half-life in episodes')
    s.add_argument('--min-affix-letters', type=int, required=True,
                   help='endings/starts only from words with at least this many letters')
    s.add_argument('--ngram-sizes', type=int, nargs='*', required=True,
                   help='interior run lengths to include, e.g. 2 3 (give none for no interior runs)')
    s.add_argument('--vowels', required=True)
    s.add_argument('--consonants', required=True)
    s.add_argument('--sizes', type=int, nargs='+', required=True, help='numbers of consonants')
    s.add_argument('--shares', type=float, nargs='+', required=True,
                   help='share thresholds: the top case must be over this share')
    s.add_argument('--leaders', action='store_true',
                   help="also write the leader over time (as the leaders command) in this pass")
    s.add_argument('--local', default=str(BASE / 'data' / 'local' / 'bonus_search'),
                   help="with --leaders: where its resumable checkpoint goes (gitignored)")
    lead = sub.add_parser('leaders', help="a search run's leader over time (leaders.csv, "
                                          'leader_runs.csv in the run directory)')
    lead.add_argument('--run', required=True, help='a finished search run directory')
    lead.add_argument('--local', default=str(BASE / 'data' / 'local' / 'bonus_search'),
                      help='where the resumable checkpoint goes (gitignored)')
    lead.add_argument('--limit', type=int, default=None,
                      help='smoke test: only the first N letter sets per size, written under --local')
    a = ap.parse_args()
    if a.cmd == 'leaders':
        leaders(a.run, a.local, a.limit)
    if a.cmd == 'search':
        bad = (set(a.vowels.upper()) | set(a.consonants.upper())) & GIVEN
        if bad:
            sys.exit(f'{"".join(sorted(bad))}: RSTLNE are given and cannot be chosen')
        search(a.out, a.start, a.end, a.min_appearances, a.half_life, a.min_affix_letters,
               a.ngram_sizes, a.vowels.upper(), a.consonants.upper(), a.sizes, a.shares,
               a.local if a.leaders else None)


if __name__ == '__main__':
    main()
