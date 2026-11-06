"""When to start buying vowels: each opening strategy's chance of winning the round, what it
spends on vowels, and its expected winnings -- the regular-play notebook's "Winning the round
after each strategy" (moved here from that cell 2026-11-06, unchanged, so scene 07's data module
reads the same numbers; the notebook cell now calls this).

Each strategy starts with the puzzle's top consonant (`first_guess.top_letters`) and calls
letters with the greedy letter walk (`letter_walk.LetterWalk.play`) up to the result of
consonant number `last_consonant`: the likeliest consonant until N consonants are called, then
the likeliest letter of all (N = None: consonants only). Each puzzle is played out on the S44
Round 1 wheel, every consonant needing a spin that loses the turn with chance `q_lose`; the
player solves once the attempt model's chance for the board reaches their threshold; after the
turn ends, the in-control and turn-start win models give the chance of winning the round. See
the notebook cell's markdown for the full description.

`round_value` is what winning the round is worth: the solver's banked total (cash + prize
worths, `games.py`) WITHOUT the vowels they paid for. `stat` is 'mean' (the notebook's
original) or 'median' (added 2026-11-06, the user's: the median Round 1 value, which a one-off
calculation on 2026-10-30 found to be $4,000 and to put "after consonant 2" first).

`notebook_inputs()` rebuilds the cell's inputs the way regular.ipynb does with its default
settings (no date filter, final spins set aside, repeats and timeouts count as failures), for a
caller outside the notebook. `NOTEBOOK_PUZZLES` is the notebook's printed puzzle count; it
checks it is the same set.
"""
import re
import string

import numpy as np
import pandas as pd
import statsmodels.api as sm

from bonus_analysis import answer_words
from build_wheel_layouts import S44_ROUND1
from first_guess import letter_set
from games import load_games, keep
from reports.games import usable_ids
from win_models import control_outcomes, turn_start_solvers, board_shares, fit, attempt_solver

VOWELS = set('AEIOU')
VOWEL_COST = 250
CONTROL_FLOOR = 1 / 3
TERMS = ['v', 'c']
ENDINGS = ('solved', 'lost the turn on a spin', 'missed a letter', 'finished in control')
PRIZE_PUZZLE = re.compile(r'PP|Prize Puzzle', re.I)
NOTEBOOK_PUZZLES = 18586


def lose_shares(mdw_taken):
    """(how much of each space loses the turn, Q_LOSE, Q_BANKRUPT). MDW/BANKRUPT is BANKRUPT,
    the wedge, BANKRUPT in thirds; with the wedge taken, its whole space is a plain $500."""
    share = {'BANKRUPT': 1, 'LOSE A TURN': 1, 'MDW/BANKRUPT': 0 if mdw_taken else 2 / 3}
    q_lose = sum(share.get(s, 0) for s in S44_ROUND1) / len(S44_ROUND1)
    q_bankrupt = q_lose - S44_ROUND1.count('LOSE A TURN') / len(S44_ROUND1)
    return share, q_lose, q_bankrupt


def win_strategies(last_consonant):
    """Each strategy, as `play` takes it: (the consonant after which every letter is allowed,
    None for never; the consonant the sequence stops after)."""
    return {'Consonants only': (None, last_consonant),
            **{f'All letters after consonant {k}': (k, last_consonant) for k in range(1, 7)}}


def fit_models(regular, att, solve_early, control_floor=CONTROL_FLOOR, terms=TERMS):
    """The three models the play-out uses, fitted on regular play: the attempt model and its
    can_solve; P(the player in control wins), before every call; and who solves, 0, 1 or 2
    turns on from a turn start. Returns a dict, with what the notebook prints from."""
    solve_model, can_solve = attempt_solver(regular, att, solve_early)
    outcomes, _, _ = control_outcomes(regular)
    X = board_shares(regular, outcomes.index).assign(const=1.0)[['const'] + terms]
    control_model = fit(outcomes['won'].astype(int), X, control_floor)
    solvers, _ = turn_start_solvers(regular)
    X = board_shares(regular, solvers.index).assign(const=1.0)[['const'] + terms]
    start_model = sm.MNLogit(solvers, X).fit(disp=False)
    return {'solve_model': solve_model, 'can_solve': can_solve, 'outcomes': outcomes,
            'control_model': control_model, 'solvers': solvers, 'start_X': X,
            'start_model': start_model}


def play_out(answers, top, play, strategies, can_solve, q_lose, q_bankrupt, p_prize,
             prize_wedge, prize_held):
    """Every way each puzzle's sequence can end: a frame of (strategy, ending, chance of ending
    there, chance of ending there holding the prize wedge, v, c); and each strategy's expected
    vowels bought over all puzzles, a vowel counting by the chance of reaching it."""
    ends, vowels = [], {name: 0.0 for name in strategies}
    for a, f in zip(answers, top):
        words = [w for w in answer_words(a) or [] if letter_set(w)]
        present = set().union(*map(letter_set, words))
        spaces = [ch for w in words for ch in w if ch in string.ascii_uppercase]
        board = lambda called: (100 * sum(ch in called for ch in spaces if ch in VOWELS) / len(spaces),
                                100 * sum(ch in called for ch in spaces if ch not in VOWELS) / len(spaces))
        for name, rule in strategies.items():
            # reach: the chance the spins and letters have kept the sequence going; able: the chance
            # the player's threshold has been reached, the highest solve chance on any board so far
            # hold: the chance the sequence is still going AND the player holds the prize wedge
            called, reach, hold, able = set(), 1.0, 1.0 if prize_held else 0.0, 0.0
            for l in play(words, present, f, *rule)[0]:
                now = max(able, can_solve(*board(called)))
                ends.append((name, 'solved', reach * (now - able), hold * (now - able), *board(called)))
                able = now
                if l in VOWELS:
                    vowels[name] += reach * (1 - able)
                else:
                    # a Lose a Turn keeps the prize, a Bankrupt takes it
                    ends.append((name, 'lost the turn on a spin', reach * (1 - able) * q_lose,
                                 hold * (1 - able) * (q_lose - q_bankrupt), *board(called)))
                    picked = (reach - hold) * p_prize if prize_wedge and l in present else 0.0
                    hold = hold * (1 - q_lose) + picked
                    reach *= 1 - q_lose
                if l not in present:
                    ends.append((name, 'missed a letter', reach * (1 - able), hold * (1 - able), *board(called)))
                    reach = hold = 0.0
                    break
                called.add(l)
            if reach:
                ends.append((name, 'finished in control', reach * (1 - able), hold * (1 - able), *board(called)))
    return pd.DataFrame(ends, columns=['strategy', 'ending', 'chance', 'chance holding', 'v', 'c']), vowels


def add_win(ends, control_model, start_model, n_puzzles, terms=TERMS):
    """Each ending's chance of winning the round, in place: the in-control model when the
    sequence finished in control, the turn-start model's 'solver is this player' otherwise, 1
    when solved. Checks every puzzle ends exactly one way."""
    X = ends[terms].assign(const=1.0)[['const'] + terms].to_numpy()
    in_control = ends['ending'] == 'finished in control'
    ends['win'] = np.where(in_control, control_model.predict(X), start_model.predict(X)[:, 2])
    ends.loc[ends['ending'] == 'solved', 'win'] = 1.0
    reached = ends.groupby('strategy')['chance'].sum() / n_puzzles
    assert np.allclose(reached, 1), reached      # every puzzle ends exactly one way
    return ends


def round_value(years, wheel_rounds, prize_won, stat='mean'):
    """What the solver banked (cash + prize worths, `games.py`) WITHOUT the vowels they paid for:
    every vowel the solver bought after their own last Bankrupt is added back at VOWEL_COST,
    before the house minimum (a solver the floor lifted keeps the floor). Solved rounds among
    `wheel_rounds` (the Prize Puzzle round left out) in USABLE games aired in the `years` years
    up to the latest air date; with `prize_won`, only rounds where the solver won a prize. A round
    whose total is unknown is left out. `stat` ('mean' or 'median') summarises the value, the net
    value and the cash part; the prizes' worth is always their mean. Returns (value, rounds, net
    value, window start, window end, cash part of the value, mean worth of the prizes won in
    those rounds, prizes)."""
    summary = {'mean': np.mean, 'median': np.median}[stat]
    games = [g for g in load_games() if keep(g)]
    usable = usable_ids(games)
    end = max(pd.Timestamp(g['air_date']) for g in games if g['air_date'])
    start = end - pd.DateOffset(years=years)
    gross, net, cash, worths = [], [], [], []
    for g in games:
        if not g['air_date'] or pd.Timestamp(g['air_date']) <= start or g['episode_id'] not in usable:
            continue
        won = {p['round_index'] for p in g['prizes']}
        for i, r in enumerate(g['rounds']):
            if r.get('wheel_round') not in wheel_rounds or PRIZE_PUZZLE.search(r['label']):
                continue
            if not r['solver'] or not r['banked'] or r['banked'][r['solver']]['total'] is None:
                continue
            if prize_won and i not in won:
                continue
            b = r['banked'][r['solver']]
            mine = [c for c in r['calls'] if c['player'] == r['solver']]
            last_bankrupt = max([j for j, c in enumerate(mine) if c['outcome'] == 'bankrupt'], default=-1)
            spent = VOWEL_COST * sum(c['letter'] in VOWELS and c['value_applied'] == -VOWEL_COST
                                     for c in mine[last_bankrupt + 1:])
            gross.append(b['total'] + spent - min(b['floor_lift'], spent))
            net.append(b['total'])
            cash.append(gross[-1] - b['prizes'])
            worths += [p['worth'] for p in g['prizes'] if p['round_index'] == i and p['worth'] is not None]
    return (summary(gross), len(gross), summary(net), start.date(), end.date(), summary(cash),
            np.mean(worths) if worths else np.nan, len(worths))


def strategy_table(ends, vowels, n_puzzles, value, cash_value=None, prize_worth=None,
                   priced_prize=False):
    """One row per strategy: P(win the round), vowels bought, spent on vowels, expected winnings
    (P(win) x (value - spent); with `priced_prize`, P(win) x (cash_value - spent) + P(win
    holding the prize) x prize_worth), and each ending's share and P(win)."""
    rows = {}
    for name in vowels:
        e = ends[ends['strategy'] == name]
        row = {'puzzles': n_puzzles,
               'P(win the round) %': round(100 * (e['chance'] * e['win']).sum() / n_puzzles, 2),
               'vowels bought': round(vowels[name] / n_puzzles, 3),
               'spent on vowels $': round(VOWEL_COST * vowels[name] / n_puzzles, 2)}
        p_win = (e['chance'] * e['win']).sum() / n_puzzles
        spent = VOWEL_COST * vowels[name] / n_puzzles
        if priced_prize:
            p_prize = (e['chance holding'] * e['win']).sum() / n_puzzles
            row['P(win holding the prize) %'] = round(100 * p_prize, 2)
            row['expected winnings $'] = round(p_win * (cash_value - spent) + p_prize * prize_worth, 2)
        else:
            row['expected winnings $'] = round(p_win * (value - spent), 2)
        for ending in ENDINGS:
            x = e[e['ending'] == ending]
            row[f'{ending}: % of puzzles'] = round(100 * x['chance'].sum() / n_puzzles, 2)
            if ending != 'solved':
                row[f'{ending}: P(win) %'] = round(100 * (x['chance'] * x['win']).sum() / x['chance'].sum(), 2)
        rows[name] = row
    after = pd.DataFrame.from_dict(rows, orient='index')
    after.index.name = 'strategy'
    return after


def notebook_inputs(repeat_is_failure=True, timeout_is_failure=True):
    """regular.ipynb's inputs at its default settings: (regular-play calls, attempts, the
    puzzles' answers, each puzzle's top consonant, the letter walk, the corpus's words)."""
    import first_guess as fg
    from letter_walk import LetterWalk
    from load import load_regular_calls, attempts

    calls = load_regular_calls()
    regular = calls[~calls['final_spin']]
    att = attempts(regular, repeat_is_failure, timeout_is_failure)
    answers = regular.drop_duplicates(['episode_id', 'round_label'])['answer'].str.upper()
    assert len(answers) == NOTEBOOK_PUZZLES, (len(answers), NOTEBOOK_PUZZLES)
    all_words, by_len, by_shape = fg.word_groups(answers)
    top, _, _ = fg.top_letters(answers, by_len, by_shape, fg.CONSONANTS)
    return regular, att, answers, top, LetterWalk(all_words), all_words
