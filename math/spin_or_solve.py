"""Once the player in control knows the answer in Round 1 or Round 2: solve now, or spin once
more and then solve? -- for the regular-play notebook (2026-10-28).

The CASES are the actual solves of the round (the solver certainly knew the answer then).
Round 2 cases come only from games whose Mystery round is Round 2
(`mystery_decision.mystery_index`). Each is scored two ways by the chance the solver wins the
GAME, through the logistic of winning on the margin to the higher-ranked opponent fitted right
after that round (`mystery_decision.after_round_fit`):

  - SOLVE NOW: bank max(round money, house minimum).
  - SPIN ONCE, THEN SOLVE, on the current (S44) wheel for the round, in thirds of a space:
      - BANKRUPT or LOSE A TURN: the solver banks nothing (round money only counts for the
        solver), and the NEXT player in seat order solves at once, banking max(their round
        money, house minimum) -- the assumption that the next player knows the answer too;
      - any other third: the solver calls the hidden consonant with the most copies (`k`) and
        banks max(round money + value x k (+ the prize), house minimum). The Million Dollar
        Wedge's third pays $0; the Wild Card's space pays its $500. With `mdw_taken`, the
        Million Dollar Wedge has been taken earlier in the round: its whole space, BANKRUPT
        thirds included, is then a plain $500 (math/RULES.md).
      - ROUND 2's two MYSTERY WEDGES (`build_wheel_layouts.S44_WEDGES`): the solver takes the
        better, for winning the game, of $1,000 a letter and a 50/50 flip ($10,000 flat, or a
        Bankrupt that hands the next player the solve). If someone flipped earlier in the round,
        a Mystery landing pays $1,000 a letter only.
    With `prize`, a prize worth that much sits on the purple $500 after the red $800
    (`PRIZE_INDEX`, the scene asset's PRIZE_POS): landing there pays $500 a letter AND the
    prize, which the solver keeps since they solve.
  Vowels are left out. A case with no hidden consonant cannot spin and is counted apart.

`threshold` fits, per consonant count, the logistic of "spinning is better" on the solver's
round money plus the next player's, and gives the sum where it crosses 50%.
"""
import collections

import pandas as pd
import statsmodels.api as sm

from build_wheel_layouts import S44_ROUND1, S44_TOP_DOLLAR, S44_WEDGES
from margins import scores_before
from mystery_decision import mystery_index, p_win_game, round_money, seat_order

HOUSE_MINIMUM = 1000
PRIZE_INDEX = 19          # the purple $500 after the red $800 (animations/assets/wheel.py PRIZE_POS)
MYSTERY_VALUE = 1000      # per letter, declined
FLIP_VALUE = 10000        # flat, a won flip
VOWELS = set('AEIOU')


def wheel_thirds(round_number=1, prize=0, mdw_taken=False, split_lose=False):
    """[(thirds, value per letter, prize, kind)] for the S44 wheel of the round; kind is
    'lose' (Bankrupt or Lose a Turn), 'mystery', 'express' or 'cash'. `mdw_taken`: the Million
    Dollar Wedge is gone, and its space is a plain $500. `split_lose` (added 2026-11-03 for the
    Wild Card model) gives 'bankrupt' and 'lose a turn' in place of 'lose'. Round 3's Express
    space is 'express' at the $1,000 printed on it."""
    layout = list(S44_ROUND1)
    layout[0] = S44_TOP_DOLLAR[round_number]
    for (rnd, pos), wedge in S44_WEDGES.items():
        if rnd == round_number and wedge == 'Mystery wedge':
            layout[pos] = 'MYSTERY'
        elif rnd == round_number and wedge == 'Express wedge':
            layout[pos] = 'EXPRESS'
        elif rnd == round_number:
            raise ValueError(f'no rule for {wedge} in round {round_number}')
    bankrupt = 'bankrupt' if split_lose else 'lose'
    out = []
    for i, s in enumerate(layout):
        if s in ('BANKRUPT', 'LOSE A TURN'):
            out.append((3, 0, 0, s.lower() if split_lose else 'lose'))
        elif s == 'MDW/BANKRUPT' and mdw_taken:
            out.append((3, 500, 0, 'cash'))
        elif s == 'MDW/BANKRUPT':
            out += [(2, 0, 0, bankrupt), (1, 0, 0, 'cash')]
        elif s == 'MYSTERY':
            out.append((3, MYSTERY_VALUE, 0, 'mystery'))
        elif s == 'EXPRESS':
            out.append((3, MYSTERY_VALUE, 0, 'express'))
        else:
            out.append((3, s, prize if prize and i == PRIZE_INDEX else 0, 'cash'))
    assert sum(t for t, *_ in out) == 72
    return out


def round_index(g, round_number):
    """The index in g['rounds'] of the game's Nth wheel round; for Round 2, only when it is
    the Mystery round. None otherwise."""
    if round_number == 2:
        return mystery_index(g)
    wheel = [i for i, r in enumerate(g['rounds']) if r['type'] == 'wheel']
    return wheel[round_number - 1] if len(wheel) >= round_number else None


def round1_index(g):
    return round_index(g, 1)


def hidden_consonants(answer, rows_before):
    """{consonant: copies} still hidden: the answer's consonants not yet called correctly."""
    shown = {str(l).upper() for l, o in zip(rows_before['letter'], rows_before['outcome'])
             if isinstance(l, str) and o in ('hit', 'buy_vowel_hit')}
    letters = [ch for ch in str(answer).upper() if ch.isalpha() and ch not in VOWELS]
    return collections.Counter(ch for ch in letters if ch not in shown)


def cases(calls, games, round_number=1):
    """One row per solve of the round in `calls` (rounds with no final spin) whose game is in
    `games` and whose seats can be read: the solver, the next player, everyone's round money
    and game total before the round, k (the most copies of a hidden consonant), and whether a
    Mystery Wedge was flipped earlier in the round."""
    by_ep = {g['episode_id']: g for g in games}
    rows, why = [], collections.Counter()
    for (eid, label), r in calls.groupby(['episode_id', 'round_label'], sort=False):
        g = by_ep.get(eid)
        if g is None:
            continue
        i = round_index(g, round_number)
        if i is None or g['rounds'][i]['label'] != label:
            continue
        if r['final_spin'].any():
            why[f'Round {round_number} with a final spin'] += 1
            continue
        r = r.sort_values('seq').reset_index(drop=True)
        solves = r.index[r['outcome'] == 'solve']
        if len(solves) == 0:
            why[f'Round {round_number} not solved'] += 1
            continue
        seats = seat_order(g, [r['player'].tolist()])
        j = solves[-1]
        me = r.at[j, 'player']
        if seats is None or me not in seats:
            why['seat order cannot be told'] += 1
            continue
        held = round_money(r)[j]
        hidden = hidden_consonants(r.at[j, 'answer'], r.iloc[:j])
        flipped = bool((r.iloc[:j]['flip'].isin(['won', 'lost'])).any())
        rows.append({'episode_id': eid, 'air_date': g['air_date'], 'me': me, 'next': seats[me],
                     'held': held, 'before': scores_before(g, i),
                     'k': max(hidden.values()) if hidden else 0, 'mystery flipped': flipped})
    return rows, why


def score(case, fit, round_number=1, prize=0, mdw_taken=False):
    """(P(win the game) solving now, P(win) spinning once then solving)."""
    me, nxt, before, held, k = case['me'], case['next'], case['before'], case['held'], case['k']
    mine, theirs = held.get(me, 0), held.get(nxt, 0)

    def bank(amount):
        end = dict(before)
        end[me] += max(amount, HOUSE_MINIMUM)
        return p_win_game(fit, end, me)

    end = dict(before)
    end[nxt] += max(theirs, HOUSE_MINIMUM)
    p_lose = p_win_game(fit, end, me)
    spin = 0.0
    for thirds, value, extra, kind in wheel_thirds(round_number, prize, mdw_taken):
        if kind == 'lose':
            p = p_lose
        elif kind == 'mystery':
            p = bank(mine + value * k)
            if not case['mystery flipped']:
                p = max(p, (bank(mine + FLIP_VALUE) + p_lose) / 2)
        else:
            p = bank(mine + value * k + extra)
        spin += thirds / 72 * p
    return bank(mine), spin


def decide(rows, fit, round_number=1, prize=0, mdw_taken=False):
    out = []
    for c in rows:
        if c['k'] == 0:
            continue
        p_now, p_spin = score(c, fit, round_number, prize, mdw_taken)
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
