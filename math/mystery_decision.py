"""Should the Mystery Wedge be flipped? -- for the regular-play notebook (2026-10-28).

Every game here has its Mystery round as Round 2 (the second wheel round); a game where it is
anywhere else, or missing, is left out of everything.

MEASURED, over the Mystery rounds (`measure`): at every call in the round, the player making it
is CURRENT, and the other two are NEXT and FOLLOWING in seat order. For each 5% band of the
puzzle filled in before the call, and each seat relative to the current player:
  - `p_solve`: the chance that seat solves the round;
  - given it solves, `p_bk`: the chance it lands on a Bankrupt (a lost Mystery flip and a wrong
    Express letter are recorded as one) from this call on;
  - given it solves with no Bankrupt, `gain`: what it banks beyond the round money it holds now;
  - given it solves after a Bankrupt, `total_bk`: what it banks.
A player who does not solve banks nothing from the round, so these settle every player's total.

DECIDED (`decide`), at each Mystery pickup (a correct consonant on the wedge), three ways:
  - decline: the letters at $1,000 each, keep control;
  - flip, won: $10,000 flat, keep control;
  - flip, lost: a Bankrupt (round money to $0), control passes to the next player.
Each is scored by the chance the deciding player wins the GAME: over the six ends of the round
(which seat solves, with or without a Bankrupt), each with that seat's banked amount, the
decider's margin to the higher-ranked opponent after Round 2 goes into the logistic fitted at
that point (`after_round2_fit`). Flipping is worth it when the average of the won and lost flips
beats declining.

The seat order comes from the turn changes in the game's wheel rounds: three players sit in one
of two cyclic orders, and each change votes for one (`seat_order`); a game with no votes, or a
tie, is left out.
"""
import collections

import numpy as np
import pandas as pd
import statsmodels.api as sm
from scipy.special import expit

from margins import raw_observations, scores_before, winners

MYSTERY_ROUND = 2


def mystery_index(g):
    """The index in g['rounds'] of the game's Mystery round when it is Round 2, else None."""
    n, found = 0, []
    for i, r in enumerate(g['rounds']):
        if r['type'] == 'wheel':
            n += 1
            if 'MYSTERY' in r['label'].upper() or any(c.get('wedge') == 'MW' for c in r['calls']):
                found.append((n, i))
    return found[0][1] if len(found) == 1 and found[0][0] == MYSTERY_ROUND else None


def seat_order(g, turns=()):
    """{player: the player whose turn follows theirs}, or None if it cannot be told.

    Three players sit in one of two cyclic orders, so every turn change between two of them
    votes for one. The changes come from the game's wheel rounds in the summary, plus `turns`
    (more sequences of player names, e.g. the loader's calls, whose names are the roster's);
    a name outside the roster is ignored. A tie (no votes, or as many each way) is None."""
    a, b, c = g['players'] if len(g['players']) == 3 else (None,) * 3
    if a is None:
        return None
    one_way = {a: b, b: c, c: a}
    seqs = [[x['player'] for x in sorted(r['calls'], key=lambda x: x['seq'])]
            for r in g['rounds'] if r['type'] == 'wheel'] + [list(t) for t in turns]
    votes = 0
    for players in seqs:
        players = [p for p in players if p in one_way]
        for p, q in zip(players, players[1:]):
            if p != q:
                votes += 1 if one_way[p] == q else -1
    if votes == 0:
        return None
    return one_way if votes > 0 else {b: a, c: b, a: c}


def banked(r, p):
    b = (r['banked'] or {}).get(p)
    return ((b['cash'] or 0) + (b['prizes'] or 0)) if b else 0


def round_money(rows):
    """Each player's round money before every call (a list of dicts, one per row), from
    `value_applied`; a Bankrupt takes it to 0."""
    held, out = collections.Counter(), []
    for _, c in rows.iterrows():
        out.append(dict(held))
        if c['outcome'] == 'bankrupt':
            held[c['player']] = 0
        elif pd.notna(c['value_applied']):
            held[c['player']] += c['value_applied']
    return out


def games_with_mystery(games, calls=None):
    """{episode_id: (game, Mystery round index, seat order)} for games whose Mystery round is
    Round 2 and whose seats can be read (from the summary, and `calls` when given); and a
    Counter of why the others were left out."""
    turns = {}
    if calls is not None:
        for (eid, _), rows in calls.sort_values('seq').groupby(['episode_id', 'round_label'], sort=False):
            turns.setdefault(eid, []).append(rows['player'].tolist())
    out, why = {}, collections.Counter()
    for g in games:
        i = mystery_index(g)
        if i is None:
            why['Mystery round not Round 2 (or none)'] += 1
            continue
        seats = seat_order(g, turns.get(g['episode_id'], ()))
        if seats is None:
            why['seat order cannot be told'] += 1
            continue
        out[g['episode_id']] = (g, i, seats)
    return out, why


def mystery_rounds(calls, games):
    """[(game, round index, seats, the round's calls in order)] for the kept games whose
    Mystery round is in `calls` (the loader keeps rounds with exact call order), with no
    final spin; and why games were left out."""
    by_ep, why = games_with_mystery(games, calls)
    out = []
    for (eid, label), rows in calls.groupby(['episode_id', 'round_label'], sort=False):
        if eid not in by_ep:
            continue
        g, i, seats = by_ep[eid]
        if g['rounds'][i]['label'] != label:
            continue
        if rows['final_spin'].any():
            why['Mystery round with a final spin'] += 1
            continue
        out.append((g, i, seats, rows.sort_values('seq')))
    found = {g['episode_id'] for g, *_ in out}
    why['Mystery round not in the loaded calls (dropped by the loader)'] += len(set(by_ep) - found)
    return out, why


def band_of(filled, total, width):
    return int(min(100 // width - 1, (100 * filled / total) // width))


def measure(rounds, width, wheel_only=False):
    """One row per (call, seat): the band, the seat relative to the caller (0 current, 1 next,
    2 following), whether it solved, and for the solver, whether it hit a Bankrupt from that
    call on, what it banked, and the round money it held at the call. `wheel_only` (added
    2026-11-03 for the Wild Card model, whose Round 4 is the Speed-Up round) takes states only
    from calls in wheel play, so a round with a final spin can be measured up to it."""
    rows = []
    for g, i, seats, r in rounds:
        solves = r[r['outcome'] == 'solve']
        if solves.empty:
            continue
        solver = solves['player'].iloc[-1]
        got = banked(g['rounds'][i], solver)
        money = round_money(r)
        bk_seqs = r.loc[(r['player'] == solver) & (r['outcome'] == 'bankrupt'), 'seq'].to_numpy()
        for (_, c), held in zip(r.iterrows(), money):
            if c['player'] not in seats or not c['total_letters'] or (wheel_only and c['phase'] != 'wheel'):
                continue
            b = band_of(c['letters_filled'], c['total_letters'], width)
            p = c['player']
            for k in range(3):
                is_solver = p == solver
                rows.append({'band': b, 'seat': k, 'solved': is_solver,
                             'bankrupt': bool(is_solver and (bk_seqs >= c['seq']).any()),
                             'banked': got if is_solver else np.nan,
                             'held': held.get(p, 0) if is_solver else np.nan})
                p = seats[p]
    return pd.DataFrame(rows)


def cell_table(m):
    """Per (band, seat): states, p_solve, solves, p_bk, gain, total_bk."""
    s = m[m['solved']]
    t = m.groupby(['band', 'seat']).agg(states=('solved', 'size'), p_solve=('solved', 'mean'))
    t['solves'] = s.groupby(['band', 'seat']).size().reindex(t.index).fillna(0).astype(int)
    t['p_bk'] = s.groupby(['band', 'seat'])['bankrupt'].mean().reindex(t.index)
    clean = s[~s['bankrupt']]
    t['gain'] = (clean['banked'] - clean['held']).groupby([clean['band'], clean['seat']]).mean().reindex(t.index)
    t['total_bk'] = s[s['bankrupt']].groupby(['band', 'seat'])['banked'].mean().reindex(t.index)
    return t


def after_round_fit(games):
    """The logistic of the won share on the margin to the higher-ranked opponent ($1,000s),
    right after the round at index `i`, over `games` as (game, i, ...) tuples; and how many
    players it was fitted on."""
    obs = []
    for g, i, _ in games:
        share = winners(g)
        if share is not None:
            obs += raw_observations(scores_before(g, i + 1), share)
    d = pd.DataFrame(obs, columns=['higher', 'lower', 'won'])
    fit = sm.GLM(d['won'], sm.add_constant(d['higher'] / 1000), family=sm.families.Binomial()).fit()
    return fit, len(d)


after_round2_fit = after_round_fit     # the Mystery round's index is Round 2's


def p_win_game(fit, totals, me):
    a, b = fit.params.iloc[0], fit.params.iloc[1]
    margin = totals[me] - max(v for p, v in totals.items() if p != me)
    return expit(a + b * margin / 1000)


def ends(cells, held, current, seats, band):
    """The six ends of the round, with `current` in control on a board in `band` and round
    money `held`: [(chance, solver, what the solver banks)]. None if a cell is missing."""
    out, players = [], [current, seats[current], seats[seats[current]]]
    for k, solver in enumerate(players):
        if (band, k) not in cells.index:
            return None
        c = cells.loc[(band, k)]
        if c['p_solve'] == 0:
            continue
        for p_end, amount in ((1 - c['p_bk'], held.get(solver, 0) + c['gain']), (c['p_bk'], c['total_bk'])):
            if p_end == 0:
                continue
            if pd.isna(p_end) or pd.isna(amount):
                return None
            out.append((c['p_solve'] * p_end, solver, amount))
    return out


def score(fit, cells, before, held, current, seats, band, me):
    """The chance `me` wins the game, averaged over the six ends of the round (`ends`), with
    `current` in control on a board in `band` and round money `held`. None if a cell is missing."""
    found = ends(cells, held, current, seats, band)
    if found is None:
        return None
    total = 0.0
    for chance, solver, amount in found:
        end = dict(before)
        end[solver] += amount
        total += chance * p_win_game(fit, end, me)
    return total


def pickups(games, margin_ok):
    """One row per Mystery pickup with the choice recorded, from the game summary (so a round
    the loader drops, e.g. a Mystery/Crossword round, is still here), in games whose Mystery
    round is Round 2: whether they flipped, the letter's appearances, the share of the puzzle
    filled in after it, the round money they held (their `value_applied` since their last
    Bankrupt) and the season. `margin`, to the higher-ranked opponent before the round, only
    for games where `margin_ok(g)` holds (their scores are trusted), else None."""
    rows = []
    for g in games:
        i = mystery_index(g)
        if i is None:
            continue
        before = scores_before(g, i) if margin_ok(g) and len(g['players']) == 3 else None
        held = collections.Counter()
        for c in sorted(g['rounds'][i]['calls'], key=lambda c: c['seq']):
            p = c['player']
            if c.get('wedge') == 'MW' and c['outcome'] == 'hit' and c.get('flip') in ('won', 'lost', 'declined'):
                filled, total, count = c.get('letters_filled'), c.get('total_letters'), c.get('count')
                rows.append({
                    'episode_id': g['episode_id'], 'season': g['season'], 'flipped': c['flip'] != 'declined',
                    'appearances': count,
                    'filled after %': (100 * (filled + (count or 0)) / total) if filled is not None and total else None,
                    'held': held[p],
                    'margin': (before[p] - max(v for q, v in before.items() if q != p)) if before and p in before else None})
            if c['outcome'] == 'bankrupt':
                held[p] = 0
            elif c.get('value_applied') is not None:
                held[p] += c['value_applied']
    return pd.DataFrame(rows)


def decide(rounds, cells, fit, width, mystery_value=1000, flip_value=10000):
    """One row per Mystery pickup with the flip recorded: the chance of winning the game if
    declined, if the flip is won and if it is lost; the flip's average; what was done
    (`choice`: declined, won or lost); and whether the player went on to win the game (their
    share of the win, a tie split; None when the game's totals are not all known)."""
    rows, skipped = [], collections.Counter()
    for g, i, seats, r in rounds:
        r = r.reset_index(drop=True)
        money = round_money(r)
        before = scores_before(g, i)
        share = winners(g)
        for j, c in r.iterrows():
            if c['wedge'] != 'MW' or c['outcome'] != 'hit' or c['flip'] not in ('won', 'lost', 'declined'):
                continue
            me = c['player']
            if j + 1 >= len(r) or me not in seats:
                skipped['no call after the pickup, or the caller has no seat'] += 1
                continue
            filled = r.at[j + 1, 'letters_filled']
            count = filled - c['letters_filled']
            if count <= 0:
                skipped['the board did not grow after the pickup'] += 1
                continue
            band = band_of(filled, c['total_letters'], width)
            held = money[j]
            options = {
                'decline': (dict(held, **{me: held.get(me, 0) + mystery_value * count}), me),
                'flip won': (dict(held, **{me: held.get(me, 0) + flip_value}), me),
                'flip lost': (dict(held, **{me: 0}), seats[me]),
            }
            p = {k: score(fit, cells, before, h, cur, seats, band, me) for k, (h, cur) in options.items()}
            if any(v is None for v in p.values()):
                skipped['a band and seat with no measurement'] += 1
                continue
            flip = (p['flip won'] + p['flip lost']) / 2
            rows.append({'episode_id': g['episode_id'], 'air_date': g['air_date'], 'player': me,
                         'band': band, 'letters': count, 'round money': held.get(me, 0),
                         'margin before the round': before[me] - max(v for q, v in before.items() if q != me),
                         'P(win) decline': p['decline'], 'P(win) flip won': p['flip won'],
                         'P(win) flip lost': p['flip lost'], 'P(win) flip': flip,
                         'flip is better': flip > p['decline'], 'flipped': c['flip'] != 'declined',
                         'choice': c['flip'], 'won the game': None if share is None else share.get(me)})
    return pd.DataFrame(rows), skipped
