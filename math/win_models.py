"""Who wins a regular-play round, from the board -- shared by the vowels-and-consonants and
regular-play notebooks.

Every function takes regular-play calls (`load.load_regular_calls()`, filtered as the notebook
filters them): every call of each round it covers, with `episode_id`, `round_label`, `seq`,
`player`, `outcome`, `letter`, `answer`, `letters_filled` and `total_letters`.

- `control_outcomes`: before every call, does the player making it win the round, and win it
  without giving up the turn?
- `field_clean_solves`: before every call, does the field solve the round with no incorrect
  guess (a missed letter, a wrong answer) from then on?
- `turn_start_solvers`: at every turn start, how many turns on the solver is (mod 3).
- `board_shares`: v, c and L for given calls, the board just BEFORE each.
- `FlooredLogit` / `fit`: a logistic regression whose chance runs from a floor to 1.

Moved here from the two notebooks on 2026-10-27, when the regular-play notebook's strategy
comparison needed both models; the notebooks' output is unchanged.
"""
import numpy as np
import pandas as pd
import statsmodels.api as sm
from scipy.special import expit
from statsmodels.base.model import GenericLikelihoodModel

from vowel_mix import vowel_state


def _solved_rounds(df):
    """Each solved round with at most three player names, cut at the solve; and how many
    rounds were never solved, and how many had more than three names."""
    rounds, unsolved, too_many = [], 0, 0
    for _, r in df.sort_values('seq').groupby(['episode_id', 'round_label'], sort=False):
        solved = (r['outcome'] == 'solve').to_numpy().nonzero()[0]
        if len(solved) == 0:
            unsolved += 1
            continue
        if r['player'].nunique() > 3:
            too_many += 1
            continue
        rounds.append(r.iloc[:solved[0] + 1])
    return rounds, unsolved, too_many


def _turns(r):
    """Which turn each call of a round is in (1, 2, ...), and whether it starts one. A turn is
    a run of calls by one player."""
    new_turn = (r['player'] != r['player'].shift()).to_numpy()
    return new_turn.cumsum(), new_turn


def control_outcomes(df):
    """Per call up to and including the solve (indexed as `df`): won (the caller solves the
    round) and won_this_turn (they solve it without control passing to anyone else first).
    Also returns how many rounds were never solved and how many had more than three names."""
    rounds, unsolved, too_many = _solved_rounds(df)
    won, this_turn = {}, {}
    for r in rounds:
        players = r['player'].to_numpy()
        solver = players[-1]
        # the solver's last turn is the one ending in the solve
        turn, _ = _turns(r)
        for idx, p, t in zip(r.index, players, turn):
            won[idx] = p == solver
            this_turn[idx] = p == solver and t == turn[-1]
    out = pd.DataFrame({'won': pd.Series(won, dtype=bool), 'won_this_turn': pd.Series(this_turn, dtype=bool)})
    return out, unsolved, too_many


def field_clean_solves(df, failures):
    """Per call up to and including the solve (indexed as `df`): clean, True when no call from
    this one through the solve, by any player, has an outcome in `failures` (a missed letter, a
    wrong answer, ...); a Bankrupt or Lose a Turn does not break it. Also returns how many rounds
    were never solved and how many had more than three names."""
    rounds, unsolved, too_many = _solved_rounds(df)
    clean = {}
    for r in rounds:
        bad = r['outcome'].isin(failures).to_numpy()
        # clean from call i on: no failure at i or after
        after = np.cumsum(bad[::-1])[::-1]
        for idx, n in zip(r.index, after):
            clean[idx] = n == 0
    return pd.Series(clean, dtype=bool, name='clean'), unsolved, too_many


def turn_start_solvers(df):
    """Per turn start (indexed as `df`): how many turns on the solver is, `(solving turn - this
    turn) mod 3`, with the players assumed to rotate in a fixed order of three: 0 the player
    starting the turn, 1 the next, 2 the one after. Every turn up to and including the solving
    one counts. Also returns how many rounds had more than three names."""
    rounds, _, too_many = _solved_rounds(df)
    solver = {}
    for r in rounds:
        turn, new_turn = _turns(r)
        for i in new_turn.nonzero()[0]:
            solver[r.index[i]] = (turn[-1] - turn[i]) % 3
    return pd.Series(solver, dtype=int, name='solver'), too_many


def solver_by_share_filled(df, band=5, seat=0):
    """[{'band', 'rate', 'starts'}]: regular.ipynb's "Who wins the puzzle, from the board at the
    start of a turn" (`turn_start_solvers`), its total-letters x letters-filled cells collapsed
    to the % of the puzzle filled in at the turn start, in `band`% bands (the user's choice,
    2026-11-18, for the bonus video): the share of turn starts in each band won by `seat` (0
    the player starting the turn). A puzzle fully filled in goes in the top band."""
    solvers, _ = turn_start_solvers(df)
    return _by_share_filled(df, solvers == seat, band)


def solved_this_turn_by_share_filled(df, band=5):
    """[{'band', 'rate', 'starts'}]: as `solver_by_share_filled`, the same turn starts in the
    same bands, but the share of them where the player starting the turn solves the puzzle IN
    THAT TURN (`control_outcomes`' won_this_turn at the turn's first call), rather than at any
    later point (the user, 2026-11-19, for the bonus video). Unsolved rounds are left out, as
    there."""
    solvers, _ = turn_start_solvers(df)
    outcomes, _, _ = control_outcomes(df)
    return _by_share_filled(df, outcomes.loc[solvers.index, 'won_this_turn'], band)


def _by_share_filled(df, won, band):
    """`won` (a bool per turn start, indexed as `df`) averaged over `band`% bands of the
    puzzle filled in at the turn start; a puzzle fully filled in goes in the top band."""
    share = 100 * df.loc[won.index, 'letters_filled'] / df.loc[won.index, 'total_letters']
    k = (share // band).clip(upper=100 // band - 1).astype(int)
    t = pd.DataFrame({'band': k, 'won': won.astype(bool)})
    g = t.groupby('band')['won'].agg(['mean', 'size'])
    return [{'band': int(b), 'rate': float(r['mean']), 'starts': int(r['size'])}
            for b, r in g.iterrows()]


def board_shares(df, index):
    """For the calls in `index`: v and c, the % of the puzzle's letters filled with vowels and
    with consonants just before the call (Y is a consonant), and L, its total letters."""
    state = vowel_state(df).loc[index]
    filled = df.loc[index, 'letters_filled']
    total = df.loc[index, 'total_letters'].astype(float)
    return pd.DataFrame({'v': 100 * state['vowel_filled'] / total,
                         'c': 100 * (filled - state['vowel_filled']) / total,
                         'L': total})


class FlooredLogit(GenericLikelihoodModel):
    """A logistic regression whose chance runs from `floor` to 1 instead of 0 to 1:
    P = floor + (1 - floor) * logistic(X b)."""

    def __init__(self, endog, exog, floor, **kwds):
        self.floor = floor
        super().__init__(endog, exog, **kwds)

    def predict(self, params, exog=None, *args, **kwargs):
        exog = self.exog if exog is None else np.asarray(exog, dtype=float)
        return self.floor + (1 - self.floor) * expit(exog @ params)

    def nloglikeobs(self, params):
        p = self.predict(params)
        return -(self.endog * np.log(p) + (1 - self.endog) * np.log1p(-p))

    def score(self, params):
        """The exact gradient of the log-likelihood (statsmodels would otherwise differentiate numerically)."""
        s = expit(self.exog @ params)
        p = self.floor + (1 - self.floor) * s
        dl_dp = self.endog / p - (1 - self.endog) / (1 - p)
        return self.exog.T @ (dl_dp * (1 - self.floor) * s * (1 - s))


def fit(y, X, floor):
    """`y` on `X` (with its `const` column) with chance floor `floor`; 0 is an ordinary
    logistic regression. Started from the ordinary fit."""
    start = sm.Logit(y, X).fit(disp=False)
    if floor == 0:
        return start
    return FlooredLogit(y, X, floor).fit(start_params=start.params.to_numpy(), method='bfgs',
                                         maxiter=1000, disp=False)


def attempt_solver(df, att, solve_early=True):
    """The attempt model and the solve chance it gives (moved here from the regular-play
    notebook's strategy cell, 2026-10-31, unchanged): a logistic of an attempt's success on v and
    c, over `att` (`load.attempts` on the calls `df`); `can_solve(v, c)` is its chance of success
    on a board, read as the CDF of the board at which a player becomes able to solve. With
    `solve_early` False, can_solve is always 0. Returns (the fitted model, can_solve)."""
    X = board_shares(df, att.index).assign(const=1.0)[['const', 'v', 'c']]
    model = sm.Logit(att['success'].astype(int), X).fit(disp=False)
    a, bv, bc = model.params
    can_solve = (lambda v, c: expit(a + bv * v + bc * c)) if solve_early else (lambda v, c: 0.0)
    return model, can_solve
