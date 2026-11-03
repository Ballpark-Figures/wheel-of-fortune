"""Final puzzles solved early by a player who then lost the game -- for the early-solves notebook.

THE QUESTION (the user's, 2026-11-03): contestants who solved the game's LAST puzzle with
consonants still left in it, and lost, where calling every remaining consonant at the LOWEST
cash value on that round's wheel would have been enough to win, in rounds with no final spin.

- **The last puzzle** is the game's last wheel or Speed-Up round. It must be a wheel round
  with no final spin and no call made under Speed-Up rules, and have an answer (a gridless
  crossword round has none).
- **Remaining consonants** are the consonant SPACES left on the board when the solver solved:
  every consonant in the answer whose letter no hit had revealed (Y counts as a consonant).
  The board the reader recorded at the solve (`total_letters - letters_filled`) must agree
  with the answer's unrevealed letters, vowels included; a round where it does not is left out
  and counted.
- **The lowest value** is the smallest cash space on that season's wheel for that round
  (`data/shared/wheel_layouts/spaces.csv`), Round 4's wheel for any round after Round 4.
- **Enough to win**: the solver's total plus what the extra consonants add beats the winner's
  total outright (a tie is not a win). The extra money goes into the final round's calls, so
  where the solver's solve was lifted to the house minimum it only counts beyond the lift.
- **Consonants needed** is the fewest further consonant calls that would have done it, calling
  the remaining letters most frequent first.

THE SECOND QUESTION (the user's, 2026-11-03, `no_call_solves`): in a last puzzle solved under
final-spin rules, the solver SOLVED WITHOUT CALLING ANYTHING on their solving turn -- no consonant
and no vowel, since a vowel can itself help solve the puzzle -- and lost, where calling one
remaining consonant first would have won the game.

- **The solving turn** is the run of the solver's own calls that ends in the solve (as in the
  final-spin notebook's `solving_turns`). It must hold nothing but the solve. A turn with any
  call before the solve, a vowel included, is left out and counted, and so is a solve whose
  previous call has no caller recorded (the recap lists letters without who called them, so the
  last one may have been the solver's).
- **Calling a consonant first** pays the round's final-spin value (`speed_up_rate`) per space
  of that consonant; the best one is the most frequent consonant left at the solve, and they
  are assumed to solve after it just the same. The same house-minimum and tie rules apply.

BOTH QUESTIONS read only last puzzles `load.load_regular_calls` would keep
(`load.regular_round_problem`): every call recorded in order (`ordering` exact), the calls
reproducing every printed board (G1), one answer, no crossword. A round whose order the reader
inferred ('Later...' in the recap) says nothing about what the solver called. The final-spin
question also leaves out a solve whose previous call the reader placed by inference.

Totals are read from the game summary (`games.py`) as `margins.final_total` reads them.
"""

import pathlib
from collections import Counter

import pandas as pd

from load import regular_round_problem
from margins import final_total, winners

LAYOUTS = pathlib.Path(__file__).resolve().parent / 'data' / 'shared' / 'wheel_layouts' / 'spaces.csv'
VOWELS = set('AEIOU')
REVEALING = ('hit', 'buy_vowel_hit')


def lowest_values():
    """{(season, round): the lowest cash value on that wheel}."""
    d = pd.read_csv(LAYOUTS)
    d = d[d['kind'] == 'cash']
    d['v'] = pd.to_numeric(d['value'])
    return {(int(s), int(r)): int(v) for (s, r), v in d.groupby(['season', 'round'])['v'].min().items()}


def last_puzzle(g):
    """The game's last wheel or Speed-Up round, or None."""
    rs = [r for r in g['rounds'] if r['type'] in ('wheel', 'speed_up')]
    return rs[-1] if rs else None


def remaining(r):
    """(Counter of the consonant letters left at the solve, letters left in all, the board's
    own count of letters left or None, the letters shown), or None when the round has no solve
    or no answer."""
    solve = [c for c in r['calls'] if c['outcome'] == 'solve']
    if not solve or not r.get('answer'):
        return None
    shown = {c['letter'] for c in r['calls'][:r['calls'].index(solve[-1])]
             if c['outcome'] in REVEALING and c['letter']}
    left = [ch for ch in r['answer'].upper() if ch.isalpha() and ch not in shown]
    s = solve[-1]
    board = (s['total_letters'] - s['letters_filled']
             if s.get('total_letters') is not None and s.get('letters_filled') is not None else None)
    return Counter(ch for ch in left if ch not in VOWELS), len(left), board, shown


def board_text(answer, shown):
    return ''.join(ch if (not ch.isalpha() or ch in shown) else '_' for ch in answer.upper())


def candidates(games, low=None):
    """(rows, why) -- one row per game that meets the question, and a Counter of why each other
    game was left out."""
    low = low or lowest_values()
    rows, why = [], Counter()
    for g in games:
        r, share = last_puzzle(g), winners(g)
        if r is None:
            why['no wheel or Speed-Up round'] += 1
            continue
        if r['type'] != 'wheel' or r.get('final_spin') or any(c['phase'] != 'wheel' for c in r['calls']):
            why['last puzzle had a final spin'] += 1
            continue
        problem = regular_round_problem(r)
        if problem:
            why['last puzzle dropped by load_regular_calls: ' + problem] += 1
            continue
        if share is None:
            why['a total is unknown'] += 1
            continue
        s = r.get('solver')
        if s not in share:
            why['last puzzle has no solver on the roster'] += 1
            continue
        if share[s] > 0:
            why['the solver won or tied'] += 1
            continue
        left = remaining(r)
        if left is None:
            why['no answer (crossword) or no solve call'] += 1
            continue
        cons, n_left, board, shown = left
        if board is not None and board != n_left:
            why['the board at the solve disagrees with the answer'] += 1
            continue
        if not cons:
            why['no consonants left'] += 1
            continue
        tot = {p: final_total(g['totals'][p]) for p in g['players']}
        winner = max(tot, key=tot.get)
        gap = tot[winner] - tot[s]
        n = min(int(r.get('wheel_round') or 4), 4)
        value = low.get((int(g['season']), n)) if g.get('season') else None
        if value is None:
            why['no wheel for the season'] += 1
            continue
        lift = ((r.get('banked') or {}).get(s) or {}).get('floor_lift') or 0
        spaces, needed = 0, None
        for k, (_, m) in enumerate(cons.most_common(), 1):
            spaces += m
            if needed is None and max(0, value * spaces - lift) > gap:
                needed, needed_spaces = k, spaces
        if needed is None:
            why['calling every consonant at the lowest value would not have won'] += 1
            continue
        rows.append({
            'consonants needed': needed,
            'air date': g['air_date'], 'season': g['season'], 'episode': g['episode_id'],
            'round': r['label'], 'category': r['category'], 'answer': r['answer'],
            'board at the solve': board_text(r['answer'], shown),
            'solver': s, 'solver total': tot[s], 'winner': winner, 'winner total': tot[winner],
            'behind by': gap, 'lowest value': value,
            'consonants left': ' '.join(f'{ch}x{m}' if m > 1 else ch for ch, m in cons.most_common()),
            'consonant letters left': len(cons), 'consonant spaces left': sum(cons.values()),
            'spaces those needed letters fill': needed_spaces,
            'money at the lowest value': max(0, value * needed_spaces - lift),
            'house-minimum lift': lift,
            'url': g['url'],
        })
    rows = pd.DataFrame(rows)
    if len(rows):
        rows = rows.sort_values(['consonants needed', 'behind by', 'air date']).reset_index(drop=True)
    return rows, why


def no_call_solves(games):
    """(rows, why) -- one row per game that meets the second question (see the module's
    docstring), and a Counter of why each other game was left out."""
    rows, why = [], Counter()
    for g in games:
        r, share = last_puzzle(g), winners(g)
        if r is None:
            why['no wheel or Speed-Up round'] += 1
            continue
        solves = [i for i, c in enumerate(r['calls']) if c['outcome'] == 'solve']
        if not solves or r['calls'][solves[-1]]['phase'] != 'speed_up':
            why['last puzzle not solved under final-spin rules'] += 1
            continue
        problem = regular_round_problem(r)
        if problem:
            why['last puzzle dropped by load_regular_calls: ' + problem] += 1
            continue
        if share is None:
            why['a total is unknown'] += 1
            continue
        s = r.get('solver')
        if s not in share:
            why['last puzzle has no solver on the roster'] += 1
            continue
        if share[s] > 0:
            why['the solver won or tied'] += 1
            continue
        i = solves[-1]
        before = r['calls'][i - 1] if i else None
        if before is not None and before['player'] == r['calls'][i]['player']:
            why['the solver called something on the solving turn'] += 1
            continue
        if before is not None and not before['player']:
            why["can't tell who called the last letter before the solve"] += 1
            continue
        if before is not None and 'order' in (before.get('inferred') or []):
            why['the call before the solve was put there by inference'] += 1
            continue
        left = remaining(r)
        if left is None:
            why['no answer (crossword)'] += 1
            continue
        cons, n_left, board, shown = left
        if board is not None and board != n_left:
            why['the board at the solve disagrees with the answer'] += 1
            continue
        if not cons:
            why['no consonants left'] += 1
            continue
        rate = r.get('speed_up_rate')
        if not rate:
            why['no final-spin value recorded'] += 1
            continue
        tot = {p: final_total(g['totals'][p]) for p in g['players']}
        winner = max(tot, key=tot.get)
        gap = tot[winner] - tot[s]
        lift = ((r.get('banked') or {}).get(s) or {}).get('floor_lift') or 0
        wins = [(ch, m) for ch, m in cons.most_common() if max(0, rate * m - lift) > gap]
        if not wins:
            why['no single consonant would have won'] += 1
            continue
        best, m = wins[0]
        prev = (f"{before['player']}: {before['letter'] or ''} {before['outcome']}".replace('  ', ' ')
                if before else '(none)')
        rows.append({
            'air date': g['air_date'], 'season': g['season'], 'episode': g['episode_id'],
            'round': r['label'], 'category': r['category'], 'answer': r['answer'],
            'board at the solve': board_text(r['answer'], shown), 'call before the solve': prev,
            'solver': s, 'solver total': tot[s], 'winner': winner, 'winner total': tot[winner],
            'behind by': gap, 'final-spin value': rate,
            'consonants left': ' '.join(f'{ch}x{k}' if k > 1 else ch for ch, k in cons.most_common()),
            'consonants that would have won': ' '.join(ch for ch, _ in wins),
            'best consonant': best, 'money from it': max(0, rate * m - lift),
            'house-minimum lift': lift,
            'url': g['url'],
        })
    rows = pd.DataFrame(rows)
    if len(rows):
        rows = rows.sort_values(['behind by', 'air date']).reset_index(drop=True)
    return rows, why
