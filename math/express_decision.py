"""Should the Express be boarded? -- for the regular-play notebook (2026-10-31), in the style of
`mystery_decision`, whose seats, measured end-of-round cells, after-round logistic and scoring
it reuses.

The Express is in the Prize Puzzle round (Round 3). A PICKUP is a correct consonant on the
Express space (`games.express_pickups`); it pays $1,000 per appearance whatever the holder does
next. Then (math/RULES.md, "EXPRESS"):

  - DECLINE: keep control and play on normally from the board after the letter.
  - BOARD: call letters with no spin, consonants $1,000 per appearance, vowels $250, until the
    puzzle is solved; a wrong letter is a BANKRUPT (round money to $0; the vowel that causes it
    is not charged) and control passes to the next player.

The ride is walked letter by letter on the real puzzle (`ride`), in ways that differ ONLY in
how a call misses:
  - GREEDY: the likeliest letter of all (`best_letter`, the strategy table's choice) on the
    board as it stands; it misses when that letter is not in the puzzle.
  - FITTED: each call misses with the chance `p_miss(v, c, L, vowel)` from a logistic fitted on
    regular play's letter calls; when it hits, the letter is the likeliest one among those
    actually in the puzzle, so the board grows exactly as greedy's would.
  - RIDE (2026-10-31): the same, with the miss chance fitted on actual Express rides
    (`ride_calls`). Those rides include riders who already know the answer and are filling in
    consonants, so this rate applies to EVERY call, the consonants after the solve moment
    included (`every_call`).
The SOLVE MOMENT is shared by all three players: one threshold u, uniform on [0, 1], read off the
attempt model (`can_solve(v, c)`), as in the strategy table. Once the board reaches it, the
rider buys no more vowels, calls every remaining consonant at $1,000 per appearance, and solves;
they bank their round money, the ride's consonants less its vowels, and the Prize Puzzle trip
(`prize`). A rider who crashes first leaves the board where the crash happened.

Every branch is scored as `mystery_decision` scores the Mystery Wedge, by the chance the rider
wins the GAME: a solve on the ride puts the rider's banked amount into the logistic fitted right
after Round 3; a crash or a decline goes through the six ends of the round measured over the
Express rounds (`mystery_decision.score`), whose banked amounts already include the trip.
Wedges and tokens a crash would take are recorded (`held_tokens`), not priced.
"""
import collections
import re

import numpy as np
import pandas as pd

import mystery_decision as md
from margins import scores_before, winners

VOWELS = set('AEIOU')
LETTERS = set('ABCDEFGHIJKLMNOPQRSTUVWXYZ')
RIDE_VALUE = 1000
VOWEL_COST = 250
EXPRESS = re.compile(r'EXPRESS', re.I)
_TOKENS = re.compile(r'WILD|MDW|MILLION|GIFT|PRIZE|1/2|HALF', re.I)


def express_index(g):
    """The index in g['rounds'] of the game's Express round (a wheel round whose label names the
    Express), or None if there is not exactly one."""
    found = [i for i, r in enumerate(g['rounds']) if r['type'] == 'wheel' and EXPRESS.search(r['label'])]
    return found[0] if len(found) == 1 else None


def express_rounds(calls, games):
    """[(game, round index, seats, the round's calls in order)] for games whose Express round is
    in `calls` (exact call order) with no final spin; and why games were left out."""
    turns = {}
    for (eid, _), rows in calls.sort_values('seq').groupby(['episode_id', 'round_label'], sort=False):
        turns.setdefault(eid, []).append(rows['player'].tolist())
    by_ep, why = {}, collections.Counter()
    for g in games:
        i = express_index(g)
        if i is None:
            why['no single Express round'] += 1
            continue
        seats = md.seat_order(g, turns.get(g['episode_id'], ()))
        if seats is None:
            why['seat order cannot be told'] += 1
            continue
        by_ep[g['episode_id']] = (g, i, seats)
    out = []
    for (eid, label), rows in calls.groupby(['episode_id', 'round_label'], sort=False):
        if eid not in by_ep or by_ep[eid][0]['rounds'][by_ep[eid][1]]['label'] != label:
            continue
        if rows['final_spin'].any():
            why['Express round with a final spin'] += 1
            continue
        g, i, seats = by_ep[eid]
        out.append((g, i, seats, rows.sort_values('seq')))
    why['Express round not in the loaded calls (dropped by the loader)'] += len(set(by_ep) - {g['episode_id'] for g, *_ in out})
    return out, why


def board(spaces, called):
    """(v, c): the % of the puzzle's letter spaces showing vowels and consonants."""
    n = len(spaces)
    return (100 * sum(ch in called for ch in spaces if ch in VOWELS) / n,
            100 * sum(ch in called for ch in spaces if ch not in VOWELS) / n)


def ride(words, called, can_solve, best_letter, p_miss=None, every_call=False):
    """Walk an Express ride from the board where the letters `called` have been called.

    Returns (solves, crashes): `solves` is a list of (chance, consonant spaces called on the ride,
    vowels bought, % of the puzzle showing at the solve moment), `crashes` a list of (chance,
    called letters at the crash). The money is left as spaces and vowels so the Express's value
    can be changed without walking again (`score`): a ride banks the value per consonant space,
    less $250 per vowel bought; every consonant still hidden at the solve moment is called after
    it. With `p_miss` None the misses are greedy's (the letter is not in the puzzle); otherwise
    each call misses with p_miss(v, c, L, is_vowel) and hits with the likeliest letter that is in
    the puzzle. With `every_call` (a miss rate fitted on actual rides, which already folds in the
    riders who know the answer), the consonants called AFTER the solve moment carry that rate
    too, so a rider can still crash on them; otherwise they are safe."""
    spaces = [ch for w in words for ch in w if ch in LETTERS]
    present = set(spaces)
    count = collections.Counter(spaces)
    called = frozenset(called)
    filled = lambda cl: 100 * sum(ch in cl for ch in spaces) / len(spaces)
    solves, crashes = [], []

    def knows(chance, cl, cons, vowels):
        """The rider knows the answer: call every remaining consonant, then solve."""
        at = filled(cl)
        if not every_call:
            solves.append((chance, cons + sum(n for l, n in count.items() if l not in VOWELS and l not in cl), vowels, at))
            return
        while chance > 1e-12:
            left = {l for l in present - cl if l not in VOWELS}
            if not left:
                break
            l, _, _ = best_letter(words, cl, left)
            q = p_miss(*board(spaces, cl), len(spaces), False)
            crashes.append((chance * q, cl))
            chance *= 1 - q
            cons += count[l]
            cl = cl | {l}
        if chance > 1e-12:
            solves.append((chance, cons, vowels, at))

    reach, able, cons, vowels = 1.0, 0.0, 0, 0
    while True:
        now = max(able, can_solve(*board(spaces, called)))
        if now > able:
            knows(reach * (now - able), called, cons, vowels)
            able = now
        left = present - called
        if not left or reach * (1 - able) <= 1e-12:
            if reach * (1 - able) > 1e-12:      # nothing left to call: the board is full, solve
                solves.append((reach * (1 - able), cons, vowels, 100.0))
            break
        if p_miss is None:
            l, _, _ = best_letter(words, called, LETTERS)
            if l not in present:
                crashes.append((reach * (1 - able), called))
                break
        else:
            l, _, _ = best_letter(words, called, left)
            q = p_miss(*board(spaces, called), len(spaces), l in VOWELS)
            crashes.append((reach * (1 - able) * q, called))
            reach *= 1 - q
        if l in VOWELS:
            vowels += 1
        else:
            cons += count[l]
        called = called | {l}
    return solves, crashes


def pickups(rounds, games_by_id):
    """One row per Express pickup with the choice recorded, in `rounds` (from `express_rounds`):
    the game, round, seats, the calls up to and including the pickup, and the choice."""
    out = []
    for g, i, seats, r in rounds:
        r = r.reset_index(drop=True)
        for e in g['express']:
            if e['round_index'] != i or e['choice'] not in ('boarded', 'declined'):
                continue
            j = r.index[r['seq'] == e['call_seq']]
            if len(j) != 1:
                continue
            out.append((g, i, seats, r, int(j[0]), e))
    return out


def walk(picks, width, can_solve, best_letter, models, answer_words):
    """The slow part: for each pickup, its facts and every ride model's walk (`ride`), with the
    money left as spaces and vowels. `score` turns these into decisions at any Express value."""
    walks, skipped = [], collections.Counter()
    for g, i, seats, r, j, e in picks:
        c = r.loc[j]
        me = c['player']
        if me not in seats or j + 1 > len(r):
            skipped['the holder has no seat'] += 1
            continue
        words = [w for w in answer_words(g['rounds'][i]['answer']) or [] if any(ch in LETTERS for ch in w)]
        if not words:
            skipped['no answer'] += 1
            continue
        letter = str(c['letter']).upper()
        spaces = [ch for w in words for ch in w if ch in LETTERS]
        copies = spaces.count(letter)
        if copies == 0:
            skipped['the pickup letter is not in the answer'] += 1
            continue
        called = {str(l).upper() for l in r.iloc[:j]['letter'].dropna()} | {letter}
        before = scores_before(g, i)
        share = winners(g)
        rec = {'g': g, 'seats': seats, 'me': me, 'held': dict(md.round_money(r)[j]), 'copies': copies,
               'before': before, 'n': len(spaces),
               'band': md.band_of(sum(ch in called for ch in spaces), len(spaces), width),
               'row': {'episode_id': g['episode_id'], 'air_date': g['air_date'], 'player': me,
                       'band': md.band_of(sum(ch in called for ch in spaces), len(spaces), width),
                       'letters': copies, 'round money': dict(md.round_money(r)[j]).get(me, 0),
                       'margin before the round': before[me] - max(v for q, v in before.items() if q != me),
                       'filled %': 100 * sum(ch in called for ch in spaces) / len(spaces),
                       'choice': e['choice'], 'boarded': e['choice'] == 'boarded', 'ride': e['ride'],
                       'won the round': e['won_round'],
                       'held_tokens': '; '.join(sorted({str(x['wedge']) for x in r.iloc[:j + 1].to_dict('records')
                                                          if x['player'] == me and x['wedge'] and _TOKENS.search(str(x['wedge']))})),
                       'won the game': None if share is None else share.get(me)},
               'rides': {}}
        for name, (pm, every) in models.items():
            solves, crashes = ride(words, called, can_solve, best_letter, pm, every)
            rec['rides'][name] = (solves, [(ch, sum(x in cl for x in spaces)) for ch, cl in crashes])
        walks.append(rec)
    return walks, skipped


def score(walks, cells, fit, width, prize, value=RIDE_VALUE):
    """Decisions at an Express worth `value` per consonant space (the pickup letter too, whether
    the holder boards or not): for each pickup, the chance of winning the game if they decline
    and if they board under each ride model, and the ride's chance of solving. Fast, so the value
    can be changed freely."""
    rows, skipped = [], collections.Counter()
    for w in walks:
        me, seats, before, n = w['me'], w['seats'], w['before'], w['n']
        held = dict(w['held'])
        held[me] = held.get(me, 0) + value * w['copies']          # the pickup letter, either way
        p_decline = md.score(fit, cells, before, held, me, seats, w['band'], me)
        out = dict(w['row'], **{'P(win) decline': p_decline})
        ok = p_decline is not None
        for name, (solves, crashes) in w['rides'].items():
            board_p = 0.0
            for chance, filled_spaces in crashes:
                if chance <= 0:
                    continue
                p = md.score(fit, cells, before, dict(held, **{me: 0}), seats[me], seats,
                             md.band_of(filled_spaces, n, width), me)
                if p is None:
                    ok = False
                    break
                board_p += chance * p
            for chance, cons, vowels, _ in solves:
                end = dict(before)
                end[me] += max(held.get(me, 0) + value * cons - VOWEL_COST * vowels, 0) + prize
                board_p += chance * md.p_win_game(fit, end, me)
            solved = sum(ch for ch, *_ in solves)
            out[f'{name}: P(solve on the ride)'] = solved
            out[f'{name}: filled % at the solve'] = sum(ch * f for ch, _, _, f in solves) / solved if solved else None
            out[f'{name}: P(win) board'] = board_p
        if not ok:
            skipped['a band and seat with no measurement'] += 1
            continue
        for name in w['rides']:
            out[f'{name}: board is better'] = out[f'{name}: P(win) board'] > p_decline
        rows.append(out)
    return pd.DataFrame(rows), skipped


def decide(picks, cells, fit, width, can_solve, best_letter, models, prize, answer_words, value=RIDE_VALUE):
    """`walk` then `score`, at an Express worth `value`."""
    walks, skipped = walk(picks, width, can_solve, best_letter, models, answer_words)
    df, more = score(walks, cells, fit, width, prize, value)
    return df, skipped + more


def ride_calls(picks, answer_words, can_solve=None):
    """One row per letter called on an actual Express ride (the holder's calls after a pickup
    they boarded, until play passes): the board before it (v, c, L), whether it was a vowel,
    and whether it missed (a `miss` or a `repeat`; the crash's Bankrupt is recorded as a
    separate call). With `can_solve`, also `knows`: the chance the rider already knows the
    answer at that call, the highest attempt-model chance on any board of the round so far (the
    solve moment's threshold, as in `ride`). Also one row per ride that ended in a solve on it:
    the % of the puzzle showing at the solve."""
    calls, solves = [], []
    for n_ride, (g, i, seats, r, j, e) in enumerate(picks):
        if e['choice'] != 'boarded':
            continue
        words = [w for w in answer_words(g['rounds'][i]['answer']) or [] if any(ch in LETTERS for ch in w)]
        spaces = [ch for w in words for ch in w if ch in LETTERS]
        if not spaces:
            continue
        me = r.at[j, 'player']
        called, knows = set(), 0.0
        for l in r.iloc[:j + 1]['letter'].dropna():
            called.add(str(l).upper())
            if can_solve is not None:
                knows = max(knows, can_solve(*board(spaces, called)))
        for k in range(j + 1, len(r)):
            c = r.loc[k]
            if c['player'] != me:
                break
            if c['outcome'] == 'solve':
                solves.append({'episode_id': g['episode_id'], 'filled %': 100 * sum(ch in called for ch in spaces) / len(spaces)})
                break
            if pd.isna(c['letter']) or c['outcome'] not in ('hit', 'buy_vowel_hit', 'miss', 'repeat'):
                continue
            l = str(c['letter']).upper()
            v, cc = board(spaces, called)
            calls.append({'ride': n_ride, 'episode_id': g['episode_id'], 'v': v, 'c': cc, 'L': len(spaces),
                          'vowel': l in VOWELS, 'missed': c['outcome'] in ('miss', 'repeat'), 'filled %': v + cc,
                          'knows': knows, 'solved on the ride': e['ride'] == 'solved'})
            called.add(l)
            if can_solve is not None:
                knows = max(knows, can_solve(*board(spaces, called)))
    return pd.DataFrame(calls), pd.DataFrame(solves)
