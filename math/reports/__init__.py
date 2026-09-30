"""Standing checks on the extraction, grouped by the question each one answers.

Every module here was once a top-level `audit_*.py` written to settle ONE argument and
then never run again -- twelve of them, of which eighteen files in `math/` had not been
run in the session that created most of them. That is how the crossword detector came to
exist in three places that disagreed (782 rounds vs 765), and how "settled" rules like the
$1,000 house minimum stayed unwired for weeks: the measurement existed, in a file nobody
opened.

So they live here as REPORTS behind one runner, `math/check.py`, whose three groups are
the three things that have to be true before the corpus is trustworthy:

    rules      do we trust the rules we are pricing with?
    conflicts  where do two sources disagree, or the recap contradict itself?
    coverage   how much did we extract, and how much of THAT is actually checked?

`python3 math/check.py all` runs every report that needs no arguments. That is the point
of the package: a check you can run after any change beats a number someone quoted once.

RENAMED FROM (a grep for an old name in an older doc or commit lands here):
    audit_wedge_cash.py        -> reports/wedge_cash.py
    audit_wedge_notation.py    -> reports/wedge_notation.py
    audit_prize_in_standings.py-> reports/prize_folding.py
    diagnose_board_typos.py    -> reports/board_typos.py
    audit_answer_vs_board.py   -> reports/answer_vs_board.py
    crosscheck_bonus.py        -> reports/bonus_sources.py
    audit_bonus_answers.py     -> reports/bonus_answers.py
    compare_agents.py          -> reports/agent_agreement.py
    audit_gate_coverage.py     -> reports/gate_coverage.py
    audit_gaps.py              -> reports/gaps.py
    audit_missed_rounds.py     -> reports/round_headers.py
    audit_inferred.py          -> reports/inferred_calls.py
    audit_analysis_inputs.py   -> reports/sufficiency.py
    audit_merged_rounds.py     -> reports/merged_rounds.py
    audit_crossword_gate.py    -> reports/crossword.py
    compare_runs.py            -> reports/run_diff.py
"""
