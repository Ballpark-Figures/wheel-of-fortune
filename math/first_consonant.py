"""What the first consonant of Round 1 is worth -- the regular-play notebook's "What the first
consonant is worth in the round, when it is correct" and the three cells after it (moved here
from those cells 2026-11-10, unchanged, so scene 18's data module reads the same numbers; the
notebook cells now call this, and keep their settings and printing).

A `Setup` carries what the cells read from the notebook before them (the puzzles, the letter
walk, the strategies, the wheel's lose shares, the three models, VALUE). Then:

  play_out      -- every puzzle containing its top consonant, played on after that consonant,
                   which is already called, correct and paid (its spin landed on cash)
  round1_fit    -- the logistic of winning the game on the margin right after Round 1
  first_walk    -- the same play-out with the vowel rule depending on the round money, per value
  worth_over_zero -- (a) the round EV of the money, (b) its bonus round EV, (c) access to vowels
                   in round cash, against the same letter for $0
  step_table    -- one value, step by step (the cell "One value, step by step")
  wedge_average -- (added 2026-11-10, the user's go-ahead for scene 18) the worth over $0 averaged
                   over the S44 Round 1 wheel's cash spaces, each value weighted by how many
                   spaces carry it

`notebook_setup()` rebuilds the notebook's inputs at its default settings, for a caller outside
the notebook.
"""
import string
from dataclasses import dataclass, field
from typing import Any, Callable

import numpy as np
import pandas as pd
from scipy.special import expit

from bonus_analysis import answer_words
from build_wheel_layouts import S44_ROUND1
from first_guess import letter_set

VOWELS = set('AEIOU')
VOWEL_COST = 250
TERMS = ['v', 'c']
ALL_LETTERS = set(string.ascii_uppercase)
CONSONANT_SET = ALL_LETTERS - VOWELS
# the average cash per letter on a paying S44 Round 1 spin, the Million Dollar Wedge's third at $0
# (early_rounds.ipynb, AVG_VALUE)
ROUND_CASH = [v for v in S44_ROUND1 if isinstance(v, int)]
ROUND_AVG_VALUE = 3 * sum(ROUND_CASH) / (3 * len(ROUND_CASH) + 1)


@dataclass
class Setup:
    answers: Any
    top: Any
    play: Callable
    best_letter: Callable
    strategies: dict
    can_solve: Callable
    q_lose: float
    q_bankrupt: float
    control_model: Any
    start_model: Any
    value: float                 # VALUE: what winning Round 1 is worth
    terms: list = field(default_factory=lambda: list(TERMS))
    # filled by play_out and first_walk
    first_copies: Any = None
    by_puzzle: Any = None
    walks: dict = field(default_factory=dict)


def _board(spaces):
    return lambda called: (100 * sum(ch in called for ch in spaces if ch in VOWELS) / len(spaces),
                           100 * sum(ch in called for ch in spaces if ch not in VOWELS) / len(spaces))


def play_out(s):
    """Each puzzle containing its top consonant, after that consonant: (strategy, puzzle, ending,
    chance, chance with no Bankrupt, v, c), with each ending's chance of winning the round. Sets
    and returns s.first_copies (copies of the top consonant, by puzzle) and s.by_puzzle; returns
    the endings too."""
    first_ends, first_copies = [], []
    for i, (a, f) in enumerate(zip(s.answers, s.top)):
        words = [w for w in answer_words(a) or [] if letter_set(w)]
        present = set().union(*map(letter_set, words))
        if f not in present:
            continue
        spaces = [ch for w in words for ch in w if ch in string.ascii_uppercase]
        first_copies.append((i, spaces.count(f)))
        board = _board(spaces)
        for name, rule in s.strategies.items():
            letters = s.play(words, present, f, *rule)[0]
            assert letters[0] == f
            # the first consonant is already called and correct, its spin already landed on cash
            called, reach, safe, able = {f}, 1.0, 1.0, 0.0
            for l in letters[1:]:
                now = max(able, s.can_solve(*board(called)))
                first_ends.append((name, i, 'solved', reach * (now - able), safe * (now - able), *board(called)))
                able = now
                if l not in VOWELS:
                    # a Lose a Turn keeps the money, a Bankrupt takes it
                    first_ends.append((name, i, 'lost the turn on a spin', reach * (1 - able) * s.q_lose,
                                       safe * (1 - able) * (s.q_lose - s.q_bankrupt), *board(called)))
                    safe *= 1 - s.q_lose
                    reach *= 1 - s.q_lose
                if l not in present:
                    first_ends.append((name, i, 'missed a letter', reach * (1 - able), safe * (1 - able), *board(called)))
                    reach = safe = 0.0
                    break
                called.add(l)
            if reach:
                first_ends.append((name, i, 'finished in control', reach * (1 - able), safe * (1 - able), *board(called)))
    first_ends = pd.DataFrame(first_ends, columns=['strategy', 'puzzle', 'ending', 'chance', 'chance no Bankrupt', 'v', 'c'])
    first_copies = pd.Series(dict(first_copies), name='copies')

    X = first_ends[s.terms].assign(const=1.0)[['const'] + s.terms].to_numpy()
    first_ends['win'] = np.where(first_ends['ending'] == 'finished in control', s.control_model.predict(X),
                                 s.start_model.predict(X)[:, 2])
    first_ends.loc[first_ends['ending'] == 'solved', 'win'] = 1.0
    by_puzzle = (first_ends.assign(w=first_ends['chance'] * first_ends['win'],
                                   w_safe=first_ends['chance no Bankrupt'] * first_ends['win'],
                                   reached=first_ends['chance'])
                 .groupby(['strategy', 'puzzle'])[['w', 'w_safe', 'reached']].sum())
    assert np.allclose(by_puzzle['reached'], 1), 'every puzzle must end exactly one way'
    by_puzzle = by_puzzle.join(first_copies, on='puzzle')
    by_puzzle['banked copies'] = by_puzzle['copies'] * by_puzzle['w_safe']
    s.first_copies, s.by_puzzle = first_copies, by_puzzle
    return first_ends, first_copies, by_puzzle


def round1_fit(all_games, usable, usable_only, theme_filter, years):
    """The logistic of winning the game on the margin right after Round 1, over the last `years`
    years: (fit, players, a, b, window start, window end, p_game(margin))."""
    import mystery_decision as md
    import spin_or_solve as sos

    win_end = max(pd.Timestamp(g['air_date']) for g in all_games if g['air_date'])
    win_start = win_end - pd.DateOffset(years=years)
    win_games = [g for g in all_games if g['air_date'] is not None and pd.Timestamp(g['air_date']) > win_start
                 and (not usable_only or g['episode_id'] in usable) and not (theme_filter and g['theme']['weird_rules'])]
    r1_fit, r1_n = md.after_round_fit([(g, sos.round_index(g, 1), None) for g in win_games
                                       if sos.round_index(g, 1) is not None])
    fa, fb = r1_fit.params
    p_game = lambda margin: expit(fa + fb * margin / 1000)
    return r1_fit, r1_n, fa, fb, win_start, win_end, p_game


def play_affordable(s, words, present, f, open_after, consonants, cash, spaces):
    """`play`'s letters, from a correct first consonant `f` with `cash` of round money: the same
    greedy choices, except that a vowel is only allowed with at least VOWEL_COST of round money.
    A consonant that hits adds ROUND_AVG_VALUE a copy; a vowel takes off VOWEL_COST."""
    letters, n = [f], 1
    while letters[-1] in present and n < consonants:
        allowed = ALL_LETTERS if open_after is not None and n >= open_after else CONSONANT_SET
        if cash < VOWEL_COST:
            allowed = allowed - VOWELS
        l = s.best_letter(words, frozenset(letters), allowed)[0]
        letters.append(l)
        if l in VOWELS:
            cash -= VOWEL_COST
        else:
            n += 1
            if l in present:
                cash += ROUND_AVG_VALUE * spaces.count(l)
    return letters


def first_walk(s, value):
    """Per (strategy, puzzle): the chance of winning the round, of winning it with no Bankrupt, and
    the vowels bought, after a correct top consonant paying `value` a copy. Kept in s.walks."""
    if value in s.walks:
        return s.walks[value]
    out = []
    answers = s.answers
    for i, k in s.first_copies.items():
        a, f = answers.iloc[i] if hasattr(answers, 'iloc') else answers[i], s.top[i]
        words = [w for w in answer_words(a) or [] if letter_set(w)]
        present = set().union(*map(letter_set, words))
        spaces = [ch for w in words for ch in w if ch in string.ascii_uppercase]
        board = _board(spaces)
        for name, rule in s.strategies.items():
            letters = play_affordable(s, words, present, f, *rule, value * k, spaces)
            called, reach, safe, able, bought, ends_ = {f}, 1.0, 1.0, 0.0, 0.0, []
            for l in letters[1:]:
                now = max(able, s.can_solve(*board(called)))
                ends_.append(('solved', reach * (now - able), safe * (now - able), *board(called)))
                able = now
                if l in VOWELS:
                    bought += reach * (1 - able)
                else:
                    ends_.append(('lost the turn on a spin', reach * (1 - able) * s.q_lose,
                                  safe * (1 - able) * (s.q_lose - s.q_bankrupt), *board(called)))
                    safe *= 1 - s.q_lose
                    reach *= 1 - s.q_lose
                if l not in present:
                    ends_.append(('missed a letter', reach * (1 - able), safe * (1 - able), *board(called)))
                    reach = safe = 0.0
                    break
                called.add(l)
            if reach:
                ends_.append(('finished in control', reach * (1 - able), safe * (1 - able), *board(called)))
            e = np.array([x[1:] for x in ends_], dtype=float)
            kinds = np.array([x[0] for x in ends_])
            Xe = np.column_stack([np.ones(len(e)), e[:, 2], e[:, 3]])
            win = np.where(kinds == 'finished in control', s.control_model.predict(Xe), s.start_model.predict(Xe)[:, 2])
            win[kinds == 'solved'] = 1.0
            out.append((name, i, (e[:, 0] * win).sum(), (e[:, 1] * win).sum(), bought))
    s.walks[value] = pd.DataFrame(out, columns=['strategy', 'puzzle', 'w', 'w_safe', 'vowels']).set_index(['strategy', 'puzzle'])
    return s.walks[value]


def game_chance(s, run, k, money, value, p_game):
    """Each puzzle's expected chance of winning the game after Round 1, for a run whose first letter
    paid `money` (a Series, by puzzle): the round won with no Bankrupt leaves the base bank plus that
    money less the vowels bought; won after a Bankrupt, the base bank alone (the money and the vowels
    paid from it are gone); lost, an opponent has banked VALUE. The base bank is VALUE less the
    letter's money at `value`-style pricing: VALUE - value x copies, the same for both runs."""
    base = s.value - value * k
    return (run['w_safe'] * p_game(base + money - VOWEL_COST * run['vowels'])
            + (run['w'] - run['w_safe']) * p_game(base)
            + (1 - run['w']) * p_game(-s.value))


def worth_over_zero(s, name, value, p_game, p_bonus_win, bonus_prize):
    """(a) the round EV of the money, (b) the bonus round EV (the money and access to vowels, vowel
    costs charged to the margin), (c) access to vowels in round cash, for a correct first consonant
    paying `value` a copy, against the same letter for $0."""
    p, z = first_walk(s, value).loc[name], first_walk(s, 0).loc[name]
    k = s.first_copies.reindex(p.index)
    a_ = (value * k * p['w_safe']).mean()
    bonus = (game_chance(s, p, k, value * k, value, p_game)
             - game_chance(s, z, k, 0 * k, value, p_game)).mean() * p_bonus_win * bonus_prize
    round_cash = ((p['w'] * (s.value - VOWEL_COST * p['vowels'])).mean()
                  - (z['w'] * (s.value - VOWEL_COST * z['vowels'])).mean())
    return a_, bonus, round_cash


def step_table(s, name, value, p_game, p_bonus_win, bonus_prize):
    """One value, step by step: (the steps table, a dict of k_mean, p_weighted, p_plain, a, cash,
    bonus, total)."""
    a_, bonus, c_cash = worth_over_zero(s, name, value, p_game, p_bonus_win, bonus_prize)
    k_mean = s.first_copies.mean()
    p_plain = first_walk(s, value).loc[name]['w_safe'].mean()
    p_weighted = a_ / (value * k_mean)
    steps = []
    for label, amount, running in (
            (f'${value:,} a copy', None, value),
            (f'times {k_mean:.3f} copies, the average when the letter is there', None, value * k_mean),
            (f'times {p_weighted:.1%}, the chance the money is banked (no Bankrupt, round won), weighted by copies '
             f'(plain average {p_plain:.1%}): expected earnings from the spin', a_, a_),
            ('plus access to vowels, in round cash', c_cash, a_ + c_cash),
            ('plus the bonus round EV (the money, and access to vowels, vowel costs charged)', bonus, a_ + c_cash + bonus)):
        steps.append({'step': label, 'this step $': amount, 'running total $': running})
    return (pd.DataFrame(steps).set_index('step'),
            dict(k_mean=k_mean, p_weighted=p_weighted, p_plain=p_plain, a=a_, cash=c_cash, bonus=bonus,
                 total=a_ + c_cash + bonus))


def wedge_average(worths, wheel=S44_ROUND1):
    """The worth over $0 averaged over the wheel's cash spaces, each value weighted by how many
    spaces carry it: (average, {value: spaces})."""
    spaces = {v: wheel.count(v) for v in sorted({v for v in wheel if isinstance(v, int)})}
    return sum(spaces[v] * worths[v] for v in spaces) / sum(spaces.values()), spaces


def notebook_setup(value_years=5, value_rounds=(1,), last_consonant=7, solve_early=True):
    """regular.ipynb's inputs to these cells at its default settings: a played-out Setup, and the
    games the Round 1 fit reads (all broadcast games, the USABLE ids)."""
    import vowel_strategy as vs
    from games import load_games
    from reports.games import usable_ids

    regular, att, answers, top, walk, _ = vs.notebook_inputs()
    models = vs.fit_models(regular, att, solve_early)
    _, q_lose, q_bankrupt = vs.lose_shares(False)
    value = vs.round_value(value_years, list(value_rounds), False, 'mean')[0]
    s = Setup(answers=answers, top=top, play=walk.play, best_letter=walk.best_letter,
              strategies=vs.win_strategies(last_consonant), can_solve=models['can_solve'],
              q_lose=q_lose, q_bankrupt=q_bankrupt, control_model=models['control_model'],
              start_model=models['start_model'], value=value)
    play_out(s)
    all_games = [g for g in load_games() if g['label'] == 'broadcast']
    return s, all_games, usable_ids(all_games)
