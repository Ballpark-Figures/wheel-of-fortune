"""After the final spin, a vowel or a consonant? -- for the final-spin notebook (2026-11-02), in the
style of `mystery_decision` and `express_decision`: the decider's own move is walked out, and
everything after play leaves them is MEASURED from real final-spin play.

PUZZLES: those played under Speed-Up rules from their first call (`speedup.final_spin_calls`
'starts'), in games where that puzzle is the last main-game round (`fs_index`; only the bonus
round follows it, so whoever ends it with the highest total wins the game), with a seat order
(`mystery_decision.seat_order`). Play rotates after every call (math/RULES.md, "The Speed-Up").
Vowels are free and pay nothing; each consonant appearance pays the spin value plus $1,000.

DECISION POINTS (`decisions`): every real turn start, for the player whose turn it is (the
DECIDER), on the real board, with the real scores entering the round and the consonant
appearances each player has called so far this round (all of it banked by whoever solves).
Their two options are the uncalled vowel and the uncalled consonant (Y a consonant) with the most
EXPECTED SPACES (`LetterWalk.expected_spaces`), checked against the real answer. The rule under
study: call the vowel when its expected spaces are at least k times the consonant's.

THE DECIDER'S TURN (`score`): a threshold u, uniform on [0, 1], read off the attempt model fitted
on final-spin turns (`can_solve(v, c)`), as in the strategy table and the Express model.
  - ABLE at the turn start (chance a0 = can_solve on the board): they call the uncalled consonant
    with the most appearances in the answer and solve. The same for both options.
  - Otherwise they call the option's letter. On a hit they solve if the new board reaches their
    threshold (chance (a1 - a0) / (1 - a0)), banking their consonant appearances, this letter's
    included, times the value. Otherwise play passes.
  - AFTER PLAY PASSES, real play (`measure`, `cell_table`): over every real turn start, by puzzle
    length group (`LENGTH_GROUPS`) and the band of the puzzle filled at the turn start, for each
    seat relative to the player whose turn it is (0 that player, 1 the next, 2 the one after):
    the chance that seat solves, and, when it does, the average consonant appearances it calls
    from that turn start to the solve. When play passes, the next player is seat 0 and the
    decider seat 2; the solver banks the appearances they called before plus that average.
The decider wins the game when their total ends highest (a tie is a share of a win, as
`margins.winners`), so P(win the game) needs no logistic here. Where both options give the same
P(win) (the game is settled either way), `better` decides by the decider's expected money from
the round: their chance of solving times what they would bank.
"""
import collections

import numpy as np
import pandas as pd

import mystery_decision as md
from build_wheel_layouts import S44_ROUND1, S44_TOP_DOLLAR
from margins import scores_before

VOWELS = set('AEIOU')
LETTERS = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
CONSONANT_BONUS = 1000
# The S44 Round 4 wheel: the base wheel with the $5,000 top dollar. The spin is re-spun until it
# lands on a dollar value (the user, 2026-11-02), so each cash space is equally likely.
S44_SPINS = [S44_TOP_DOLLAR[4]] + [s for s in S44_ROUND1[1:] if isinstance(s, int)]


def s44_values(bonus=CONSONANT_BONUS):
    """The values per consonant on the S44 Round 4 wheel with `bonus` added to the spin, and
    each value's share of the cash spaces."""
    values = sorted(set(v + bonus for v in S44_SPINS))
    return values, {v: sum(s + bonus == v for s in S44_SPINS) / len(S44_SPINS) for v in values}


S44_VALUES, S44_WEIGHTS = s44_values()
# Puzzle lengths (total letters) for the measured cells: [lo, hi)
LENGTH_GROUPS = [(0, 15), (15, 20), (20, 25), (25, 1000)]


def length_group(n):
    for lo, hi in LENGTH_GROUPS:
        if lo <= n < hi:
            return f'{lo}-{hi - 1}' if hi < 1000 else f'{lo}+'
    raise ValueError(n)


def band_of(filled_pct, width):
    return int(min(filled_pct, 100 - 1e-9) // width * width)


def fs_index(g):
    """The index of the game's first round played under Speed-Up rules from its first call, if
    only the bonus round follows it; else None, and why."""
    for i, r in enumerate(g['rounds']):
        if (r['type'] == 'speed_up' and not r.get('continues_fragment')
                and not any(c['phase'] == 'wheel' for c in r['calls'])):
            if any(x['type'] != 'bonus' for x in g['rounds'][i + 1:]):
                return None, 'a main-game round follows the final-spin puzzle'
            return i, None
    return None, 'no puzzle played under Speed-Up rules from its first call'


def fs_rounds(fs_calls, all_calls, games):
    """[(game, round index, seats, the round's calls in order)] for each game whose final-spin
    puzzle is in `fs_calls` (`final_spin_calls(..., 'starts')`); and why games were left out.
    `all_calls` gives the turn changes for the seat order."""
    turns = {}
    for (eid, _), rows in all_calls.sort_values('seq').groupby(['episode_id', 'round_label'], sort=False):
        turns.setdefault(eid, []).append(rows['player'].tolist())
    by_ep, why = {}, collections.Counter()
    for g in games:
        i, reason = fs_index(g)
        if i is None:
            why[reason] += 1
            continue
        seats = md.seat_order(g, turns.get(g['episode_id'], ()))
        if seats is None:
            why['seat order cannot be told'] += 1
            continue
        by_ep[g['episode_id']] = (g, i, seats)
    out = []
    for (eid, label), rows in fs_calls.groupby(['episode_id', 'round_label'], sort=False):
        if eid not in by_ep or by_ep[eid][0]['rounds'][by_ep[eid][1]]['label'] != label:
            continue
        g, i, seats = by_ep[eid]
        if set(rows['player']) - set(seats):
            why['a caller outside the roster'] += 1
            del by_ep[eid]
            continue
        out.append((g, i, seats, rows.sort_values('seq')))
    why['final-spin puzzle not in the loaded calls (dropped by the loader)'] += \
        len(set(by_ep) - {g['episode_id'] for g, *_ in out})
    return out, why


def _spaces(answer):
    return [ch for ch in answer.upper() if ch in LETTERS]


def _turn_starts(rows, answer):
    """For each turn of a round (a run of calls by one player): (its player, the letters called
    before it, each player's consonant appearances called before it), and the solver."""
    spaces = _spaces(answer)
    called, apps, out, solver = set(), collections.Counter(), [], None
    prev = None
    for _, c in rows.iterrows():
        if c['player'] != prev:
            out.append((c['player'], frozenset(called), dict(apps)))
            prev = c['player']
        if c['outcome'] == 'solve':
            solver = c['player']
            break
        l = c['letter'].upper() if isinstance(c['letter'], str) and len(c['letter']) == 1 else None
        if l is None:
            continue
        called.add(l)
        if c['outcome'] == 'hit' and l not in VOWELS:
            apps[c['player']] += spaces.count(l)
    return out, solver


def solve_chances(rounds):
    """The final-spin attempt model's data: one row per CHANCE TO SOLVE, i.e. every hit (a letter
    in the puzzle), with the board right after it (v, c: % of the letters filled with vowels and
    with consonants); `success` if the same player's next call is the correct solve, else a
    failure (play passed, or a wrong answer). A solve with no letter first in its turn has no
    failures to set against it, so it is left out and counted."""
    rows, no_letter = [], 0
    for g, i, seats, calls in rounds:
        spaces = _spaces(calls['answer'].iat[0])
        called, cs = set(), calls.to_dict('records')
        for j, c in enumerate(cs):
            if c['outcome'] == 'solve':
                if j == 0 or cs[j - 1]['player'] != c['player']:
                    no_letter += 1
                break
            l = c['letter'].upper() if isinstance(c['letter'], str) and len(c['letter']) == 1 else None
            if l is None:
                continue
            called.add(l)
            if c['outcome'] in ('hit', 'buy_vowel_hit'):
                nxt = cs[j + 1] if j + 1 < len(cs) else None
                success = nxt is not None and nxt['player'] == c['player'] and nxt['outcome'] == 'solve'
                rows.append({'v': 100 * sum(ch in called for ch in spaces if ch in VOWELS) / len(spaces),
                             'c': 100 * sum(ch in called for ch in spaces if ch not in VOWELS) / len(spaces),
                             'success': success})
    return pd.DataFrame(rows), no_letter


def solve_model(rounds):
    """logit P(solve | a chance to) = a + b_v v + b_c c over `solve_chances`; returns (the fitted
    model, can_solve(v, c), the chances, how many solves with no letter first were left out).
    can_solve is read, as in the strategy table, as the CDF of the board at which a player
    becomes able to solve."""
    import statsmodels.api as sm
    from scipy.special import expit
    d, no_letter = solve_chances(rounds)
    X = d[['v', 'c']].assign(const=1.0)[['const', 'v', 'c']]
    model = sm.Logit(d['success'].astype(int), X).fit(disp=False)
    a, bv, bc = model.params
    return model, (lambda v, c: expit(a + bv * v + bc * c)), d, no_letter


def _filled(spaces, called):
    return 100 * sum(ch in called for ch in spaces) / len(spaces)


def _offset(seats, p, q):
    return 0 if q == p else 1 if seats[p] == q else 2


def measure(rounds, width):
    """One row per real turn start: length group, band filled at the start, and for each seat
    relative to the player whose turn it is, whether it solved and the consonant appearances it
    called from this turn start to its solve."""
    rows = []
    for g, i, seats, calls in rounds:
        answer = calls['answer'].iat[0]
        spaces = _spaces(answer)
        starts, solver = _turn_starts(calls, answer)
        solver_all = 0
        if solver is not None:
            # every consonant appearance the solver called this round
            for _, c in calls.iterrows():
                if c['outcome'] == 'solve':
                    break
                l = c['letter'].upper() if isinstance(c['letter'], str) and len(c['letter']) == 1 else None
                if c['player'] == solver and c['outcome'] == 'hit' and l and l not in VOWELS:
                    solver_all += spaces.count(l)
        for p, called, apps in starts:
            row = {'episode_id': g['episode_id'], 'length': length_group(len(spaces)),
                   'band': band_of(_filled(spaces, called), width)}
            for k in range(3):
                row[f'solved {k}'] = False
                row[f'future {k}'] = np.nan
            if solver is not None:
                k = _offset(seats, p, solver)
                row[f'solved {k}'] = True
                row[f'future {k}'] = solver_all - apps.get(solver, 0)
            rows.append(row)
    return pd.DataFrame(rows)


def cell_table(m):
    """{(length group, band): per seat 0-2, (P(solves), average future appearances when it does),
    and the number of turn starts}, plus the same pooled over lengths for empty cells."""
    def cells(d, keys):
        out = {}
        for key, x in d.groupby(keys):
            out[key] = ([(x[f'solved {k}'].mean(), x.loc[x[f'solved {k}'], f'future {k}'].mean()
                          if x[f'solved {k}'].any() else 0.0) for k in range(3)], len(x))
        return out
    return {'by length': cells(m, ['length', 'band']),
            'pooled': {k[0] if isinstance(k, tuple) else k: v for k, v in cells(m, ['band']).items()}}


def _cell(cells, length, band):
    c = cells['by length'].get((length, band))
    if c is not None:
        return c[0], False
    # pooled over lengths; a band no turn start reached takes the nearest one that some did
    return cells['pooled'][min(cells['pooled'], key=lambda b: abs(b - band))][0], True


def decisions(rounds, walk, answer_words, can_solve, width):
    """One row per real turn start with a choice (an uncalled vowel and an uncalled consonant):
    what the decision needs, everything but the value per consonant."""
    rows, skipped = [], collections.Counter()
    for g, i, seats, calls in rounds:
        answer = calls['answer'].iat[0]
        spaces = _spaces(answer)
        present = set(spaces)
        words = [w for w in answer_words(answer) or [] if any(ch in LETTERS for ch in w)]
        enter = scores_before(g, i)
        if set(enter) != set(seats):
            skipped['scores and seats name different players'] += 1
            continue
        starts, _ = _turn_starts(calls, answer)
        for t, (p, called, apps) in enumerate(starts):
            vowels = [l for l in 'AEIOU' if l not in called]
            cons = [l for l in LETTERS if l not in VOWELS and l not in called]
            if not vowels or not cons:
                skipped['no uncalled vowel, or no uncalled consonant'] += 1
                continue
            e = walk.expected_spaces(words, called)
            ev = {l: e[LETTERS.index(l)] for l in vowels}
            ec = {l: e[LETTERS.index(l)] for l in cons}
            bv = max(vowels, key=lambda l: (ev[l], -LETTERS.index(l)))
            bc = max(cons, key=lambda l: (ec[l], -LETTERS.index(l)))
            if ev[bv] == 0 and ec[bc] == 0:
                skipped['no uncalled letter with any expected space'] += 1
                continue
            board = lambda cl: (100 * sum(ch in cl for ch in spaces if ch in VOWELS) / len(spaces),
                                100 * sum(ch in cl for ch in spaces if ch not in VOWELS) / len(spaces))
            a0 = float(can_solve(*board(called)))
            left = [l for l in present if l not in VOWELS and l not in called]
            able_app = max((spaces.count(l) for l in left), default=0)
            real = _real_call(calls, t)
            opt = {}
            for name, l in (('vowel', bv), ('consonant', bc)):
                hit = l in present
                after = called | {l}
                a1 = float(can_solve(*board(after))) if hit else a0
                gain = spaces.count(l) if hit and l not in VOWELS else 0
                opt[name] = {'letter': l, 'hit': hit, 'a1': a1, 'gain': gain,
                             'cell key': (length_group(len(spaces)), band_of(_filled(spaces, after), width))}
                # as the player sees it: every number of spaces the letter could fill, with its
                # chance from the words sharing each blank pattern -> (chance, a1, gain, cell key)
                v0, c0 = board(called)
                filled0 = sum(ch in called for ch in spaces)
                seen = []
                for n, pn in enumerate(walk.spaces_dist(words, called, l)):
                    if pn <= 0:
                        continue
                    step = 100 * n / len(spaces)
                    a1n = float(can_solve(v0 + step, c0)) if l in VOWELS else float(can_solve(v0, c0 + step))
                    seen.append((pn, max(a1n, a0), 0 if l in VOWELS else n,
                                 (length_group(len(spaces)), band_of(100 * min(filled0 + n, len(spaces)) / len(spaces), width))))
                opt[name]['seen'] = seen
            others = [seats[p], seats[seats[p]]]
            rows.append({'episode_id': g['episode_id'], 'season': g['season'], 'player': p,
                         'turn': t + 1, 'filled %': _filled(spaces, called), 'length': len(spaces),
                         'margin': enter[p] - max(enter[q] for q in others),
                         'vowel': bv, 'consonant': bc, 'E vowel': ev[bv], 'E consonant': ec[bc],
                         'ratio': ev[bv] / ec[bc] if ec[bc] > 0 else np.inf,
                         'real call': real, 'a0': a0, 'able app': able_app,
                         'enter': (enter[p], enter[others[0]], enter[others[1]]),
                         'apps': (apps.get(p, 0), apps.get(others[0], 0), apps.get(others[1], 0)),
                         'options': opt})
    return pd.DataFrame(rows), skipped


def _real_call(calls, t):
    """What the player did with turn t: 'vowel', 'consonant', or 'solve' with no letter first."""
    prev, n = None, -1
    for _, c in calls.iterrows():
        if c['player'] != prev:
            n += 1
            prev = c['player']
        if n == t:
            if c['outcome'] == 'solve':
                return 'solve'
            l = c['letter'].upper() if isinstance(c['letter'], str) else ''
            return 'vowel' if l in VOWELS else 'consonant' if l else 'other'
    return 'other'


def _win(totals):
    """The decider's (index 0) share of the win, from the three end totals."""
    best = max(totals)
    leaders = [k for k, v in enumerate(totals) if v == best]
    return 1 / len(leaders) if 0 in leaders else 0.0


def _after_call(row, value, cells, a1, gain, key):
    """(P(win the game), the decider's expected money from the round) for a decider not able at
    the turn start, once their letter gives the board `key` (length group, band), solve chance a1
    and `gain` consonant appearances."""
    e, a = row['enter'], row['apps']
    cell, _ = _cell(cells, *key)
    mine = a[0] + gain
    s_now = (a1 - row['a0']) / (1 - row['a0']) if row['a0'] < 1 else 0.0
    w_now = _win((e[0] + mine * value, e[1], e[2]))
    # play passes: seat 0 is the next player, 1 the one after, 2 the decider
    banks = (a[1], a[2], mine)
    w_pass, p_any = 0.0, 0.0
    for k, (p, future) in enumerate(cell):
        t = [e[0], e[1], e[2]]
        t[(1, 2, 0)[k]] += (banks[k] + future) * value
        w_pass += p * _win(tuple(t))
        p_any += p
    w_pass += max(0.0, 1 - p_any) * _win(e)
    p_me, future_me = cell[2]
    m_pass = p_me * (mine + future_me) * value
    return (s_now * w_now + (1 - s_now) * w_pass,
            s_now * mine * value + (1 - s_now) * m_pass)


def _p_win(row, name, value, cells, seen=False):
    """(P(win the game), the decider's expected money from the round) calling option `name`: on
    the real answer, or (`seen`) averaged over every number of spaces the letter could fill, as the
    player sees the board."""
    e, a = row['enter'], row['apps']
    o = row['options'][name]
    # able at the turn start: the biggest remaining consonant, then solve
    able_bank = (a[0] + row['able app']) * value
    w_able = _win((e[0] + able_bank, e[1], e[2]))
    if seen:
        parts = [(p, _after_call(row, value, cells, a1, gain, key)) for p, a1, gain, key in o['seen']]
        rest = (sum(p * r[0] for p, r in parts), sum(p * r[1] for p, r in parts))
    else:
        rest = _after_call(row, value, cells, o['a1'], o['gain'], o['cell key'])
    return (row['a0'] * w_able + (1 - row['a0']) * rest[0],
            row['a0'] * able_bank + (1 - row['a0']) * rest[1])


def score(dec, cells, value):
    """dec with, at one value per consonant, P(win the game) and the decider's expected money from
    the round (`EV`) for each option, on the real answer and as the player sees the board
    (`seen ...`); and how many option boards on the real answer had no measured cell for their
    length group (pooled instead)."""
    out = dec[['episode_id', 'season', 'player', 'turn', 'filled %', 'length', 'margin', 'vowel', 'consonant',
               'E vowel', 'E consonant', 'ratio', 'real call', 'a0']].copy()
    for name in ('vowel', 'consonant'):
        for pre, seen in (('', False), ('seen ', True)):
            r = [_p_win(row, name, value, cells, seen) for _, row in dec.iterrows()]
            out[f'{pre}P(win) {name}'] = [x[0] for x in r]
            out[f'{pre}EV {name}'] = [x[1] for x in r]
    pooled = sum(_cell(cells, *r['options'][n]['cell key'])[1] for _, r in dec.iterrows() for n in ('vowel', 'consonant'))
    return out, pooled


def better(s, seen=True, tol=1e-4):
    """'vowel', 'consonant' or 'same' at each decision point: by P(win the game), and where the
    two are within `tol` (the game is settled either way), by the decider's expected money from
    the round."""
    pre = 'seen ' if seen else ''
    dw = s[f'{pre}P(win) vowel'] - s[f'{pre}P(win) consonant']
    dm = s[f'{pre}EV vowel'] - s[f'{pre}EV consonant']
    return pd.Series(np.where(dw > tol, 'vowel', np.where(dw < -tol, 'consonant',
                     np.where(dm > 0.5, 'vowel', np.where(dm < -0.5, 'consonant', 'same')))), index=s.index)


def by_k(scored, ks):
    """For each k: the mean P(win the game) when the vowel is called iff its expected spaces are
    at least k times the consonant's, and the share of decisions that call the vowel."""
    rows = []
    for k in ks:
        v = scored['ratio'] >= k
        rows.append({'k': k, 'vowel %': 100 * v.mean(),
                     'P(win) %': 100 * np.where(v, scored['P(win) vowel'], scored['P(win) consonant']).mean()})
    return pd.DataFrame(rows).set_index('k')
