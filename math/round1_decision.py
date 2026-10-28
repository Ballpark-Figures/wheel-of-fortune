"""Once the player in control knows the Round 1 answer: solve now, or spin once more and then
solve? -- for the regular-play notebook (2026-10-28).

The CASES are the actual Round 1 solves (the solver certainly knew the answer then). Each is
scored two ways by the chance the solver wins the GAME, through the logistic of winning on the
margin to the higher-ranked opponent fitted right after Round 1
(`mystery_decision.after_round_fit`):

  - SOLVE NOW: bank max(round money, house minimum).
  - SPIN ONCE, THEN SOLVE, on the current (S44) Round 1 wheel in thirds of a space:
      - BANKRUPT or LOSE A TURN: the solver banks nothing (round money only counts for the
        solver), and the NEXT player in seat order solves at once, banking max(their round
        money, house minimum) -- the assumption that the next player knows the answer too;
      - any other third: the solver calls the hidden consonant with the most copies (`k`) and
        banks max(round money + value x k (+ the prize), house minimum). The Million Dollar
        Wedge's third pays $0; the Wild Card's space pays its $500.
    With `prize`, a prize worth that much sits on the purple $500 after the red $800
    (`PRIZE_INDEX`, the scene asset's PRIZE_POS): landing there pays $500 a letter AND the
    prize, which the solver keeps since they solve.
  Vowels are left out. A case with no hidden consonant cannot spin and is counted apart.

`threshold` fits, per consonant count, the logistic of "spinning is better" on the solver's
round money plus the next player's, and gives the sum where it crosses 50%.
"""
import collections

import numpy as np
import pandas as pd
import statsmodels.api as sm

from build_wheel_layouts import S44_ROUND1
from margins import scores_before, winners
from mystery_decision import banked, p_win_game, round_money, seat_order

HOUSE_MINIMUM = 1000
PRIZE_INDEX = 19          # the purple $500 after the red $800 (animations/assets/wheel.py PRIZE_POS)
VOWELS = set('AEIOU')


def wheel_thirds(prize=0):
    """[(thirds, value per letter, prize, loses the turn)] for the S44 Round 1 wheel."""
    out = []
    for i, s in enumerate(S44_ROUND1):
        if s in ('BANKRUPT', 'LOSE A TURN'):
            out.append((3, 0, 0, True))
        elif s == 'MDW/BANKRUPT':
            out += [(2, 0, 0, True), (1, 0, 0, False)]
        elif prize and i == PRIZE_INDEX:
            out.append((3, s, prize, False))
        else:
            out.append((3, s, 0, False))
    assert sum(t for t, *_ in out) == 72
    return out


def round1_index(g):
    return next((i for i, r in enumerate(g['rounds']) if r['type'] == 'wheel'), None)


def hidden_consonants(answer, rows_before):
    """{consonant: copies} still hidden: the answer's consonants not yet called correctly."""
    shown = {str(l).upper() for l, o in zip(rows_before['letter'], rows_before['outcome'])
             if isinstance(l, str) and o in ('hit', 'buy_vowel_hit')}
    letters = [ch for ch in str(answer).upper() if ch.isalpha() and ch not in VOWELS]
    return collections.Counter(ch for ch in letters if ch not in shown)


def cases(calls, games):
    """One row per Round 1 solve in `calls` (rounds with no final spin) whose game is in
    `games` and whose seats can be read: the solver, the next player, everyone's round money
    and game total before the round, and k (the most copies of a hidden consonant)."""
    by_ep = {g['episode_id']: g for g in games}
    rows, why = [], collections.Counter()
    for (eid, label), r in calls.groupby(['episode_id', 'round_label'], sort=False):
        g = by_ep.get(eid)
        if g is None:
            continue
        i = round1_index(g)
        if i is None or g['rounds'][i]['label'] != label:
            continue
        if r['final_spin'].any():
            why['Round 1 with a final spin'] += 1
            continue
        r = r.sort_values('seq').reset_index(drop=True)
        solves = r.index[r['outcome'] == 'solve']
        if len(solves) == 0:
            why['Round 1 not solved'] += 1
            continue
        seats = seat_order(g, [r['player'].tolist()])
        j = solves[-1]
        me = r.at[j, 'player']
        if seats is None or me not in seats:
            why['seat order cannot be told'] += 1
            continue
        held = round_money(r)[j]
        hidden = hidden_consonants(r.at[j, 'answer'], r.iloc[:j])
        rows.append({'episode_id': eid, 'air_date': g['air_date'], 'game': g, 'index': i,
                     'me': me, 'next': seats[me], 'held': held, 'before': scores_before(g, i),
                     'k': max(hidden.values()) if hidden else 0})
    return rows, why


def score(case, fit, prize=0):
    """(P(win the game) solving now, P(win) spinning once then solving)."""
    me, nxt, before, held = case['me'], case['next'], case['before'], case['held']
    mine, theirs = held.get(me, 0), held.get(nxt, 0)
    now = dict(before)
    now[me] += max(mine, HOUSE_MINIMUM)
    p_now = p_win_game(fit, now, me)
    spin = 0.0
    for thirds, value, extra, loses in wheel_thirds(prize):
        end = dict(before)
        if loses:
            end[nxt] += max(theirs, HOUSE_MINIMUM)
        else:
            end[me] += max(mine + value * case['k'] + extra, HOUSE_MINIMUM)
        spin += thirds / 72 * p_win_game(fit, end, me)
    return p_now, spin


def decide(rows, fit, prize=0):
    out = []
    for c in rows:
        if c['k'] == 0:
            continue
        p_now, p_spin = score(c, fit, prize)
        mine, theirs = c['held'].get(c['me'], 0), c['held'].get(c['next'], 0)
        out.append({'episode_id': c['episode_id'], 'k': c['k'], 'held': mine, 'next held': theirs,
                    'held + next held': mine + theirs,
                    'margin before the round': c['before'][c['me']] - max(v for p, v in c['before'].items() if p != c['me']),
                    'P(win) solve': p_now, 'P(win) spin': p_spin, 'spin is better': p_spin > p_now})
    return pd.DataFrame(out)


def threshold(d):
    """The logistic of 'spin is better' on round money + the next player's ($1,000s): its
    coefficients and the sum where it crosses 50% (None if every case agrees)."""
    y = d['spin is better'].astype(int)
    if y.nunique() < 2:
        return None
    X = sm.add_constant(d['held + next held'] / 1000)
    f = sm.Logit(y, X).fit(disp=False)
    a, b = f.params.iloc[0], f.params.iloc[1]
    return {'a': a, 'b': b, 'threshold $': -1000 * a / b}
