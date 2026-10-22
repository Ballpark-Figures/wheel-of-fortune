"""The calls and turns after the final spin -- shared by the final-spin, prize-round and
vowels-and-consonants notebooks (2026-10-22; before that each notebook carried its own copy).

`final_spin_calls(df, mode)` picks the puzzles (`df` is `load.load_regular_calls()`, or a date
slice of it):
  'starts'    puzzles played under Speed-Up rules from their first call: every call is in the
              Speed-Up phase, and the round does not continue a wheel fragment;
  'includes'  every puzzle with at least one Speed-Up call, keeping only the calls FROM its first
              Speed-Up call on. The board at each call still shows the letters revealed before
              the final spin, fragment included. A round flagged as holding both phases but with
              no call marked cannot be split, so it is kept whole.

`turns(df)` is the final-spin notebook's unit: a TURN is a run of consecutive calls by one
player, a SUCCESS if it ends with them solving the puzzle; every turn up to and including the
solving one counts, and in a puzzle nobody solved every turn is a failure.
"""
import pandas as pd


def n_puzzles(df):
    return df.groupby(['episode_id', 'round_label']).ngroups


def final_spin_calls(df, mode, report=True):
    """The calls each MODE keeps (see the module docstring)."""
    df = df.sort_values(['episode_id', 'round_label', 'seq'])
    key = [df['episode_id'], df['round_label']]
    su = df['phase'] == 'speed_up'
    unknown = df['phase'].isna().groupby(key).transform('all')
    if mode == 'starts':
        all_su = su.groupby(key).transform('all')
        return df[all_su & ~df['continues_fragment']]
    if mode == 'includes':
        if report:
            print(f"{n_puzzles(df[unknown]):,} round(s) holding both phases with no call marked, kept whole")
        from_first_su = su.groupby(key).cummax()
        return df[from_first_su | unknown]
    raise ValueError(f"MODE must be 'starts' or 'includes', not {mode!r}")


def turns(df):
    """One row per turn: `first_call` (the index of its first call in `df`), `fragment` (its
    puzzle continues a wheel fragment), the board at its start (`filled`, `total`) and
    `success`."""
    rows = []
    for _, r in df.sort_values('seq').groupby(['episode_id', 'round_label'], sort=False):
        solved = (r['outcome'] == 'solve').to_numpy().nonzero()[0]
        if len(solved):
            r = r.iloc[:solved[0] + 1]
        turn = (r['player'] != r['player'].shift()).cumsum()
        for _, t in r.groupby(turn, sort=True):
            rows.append({'first_call': t.index[0], 'fragment': bool(t['continues_fragment'].iat[0]),
                         'filled': t['letters_filled'].iat[0], 'total': t['total_letters'].iat[0],
                         'success': bool((t['outcome'] == 'solve').any())})
    return pd.DataFrame(rows, columns=['first_call', 'fragment', 'filled', 'total', 'success'])
