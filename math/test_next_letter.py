#!/usr/bin/env python3
"""`next_letter.PatternRates` must choose exactly what `regular.ipynb`'s rule chooses.

The slow reference below is the notebook's `pattern_for` / `word_rates` / `best_letter`
copied VERBATIM (regular.ipynb, "Next consonant now, or vowels first?"), with its
globals passed in. Both are played through whole games on real puzzles, from every
letter and from consonants only, and every single choice must match: the letter, the
tie flag and the seen-once count. A synthetic case comes first, built so a wrong pattern
match gives a different answer.

    python3 math/test_next_letter.py [n_puzzles]
"""
import pathlib
import string
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import next_letter as N  # noqa: E402

OK = []


def check(cond, what):
    assert cond, what
    OK.append(what)
    print("  PASS  %s" % what)


# ---- the notebook's rule, verbatim (globals made parameters) ----------------------
def letter_set(w):
    return {ch for ch in w if ch in string.ascii_uppercase}


def pattern_for(w, called):
    """The word as the board shows it once `called` are called: those letters in place, other letters `_`."""
    return ''.join(ch if ch in called or ch not in string.ascii_uppercase else '_' for ch in w)


def make_reference(all_words):
    _groups = {}
    _rates = {}

    def word_rates(w, called):
        if called not in _groups:
            g = {}
            for x in all_words:
                if letter_set(x):
                    g.setdefault(pattern_for(x, called), []).append(letter_set(x))
            _groups[called] = g
        p = pattern_for(w, called)
        sets = _groups[called][p]
        if (called, p) not in _rates:
            _rates[called, p] = {l: sum(l in s for s in sets) / len(sets) for l in string.ascii_uppercase}
        return _rates[called, p], len(sets)

    def best_letter(words, called, allowed):
        miss = {l: 1.0 for l in allowed if l not in called}
        once = 0
        for w in words:
            r, n = word_rates(w, called)
            once += n == 1
            for l in miss:
                miss[l] *= 1 - r[l]
        best = min(miss.values())
        winners = sorted(l for l in miss if miss[l] == best)
        return winners[0], len(winners) > 1, once

    return best_letter


def synthetic():
    print("synthetic")
    words = ["CAT", "CAT", "COT", "CUT", "TAT", "DOG", "IT'S", "HE'S"]
    pr = N.PatternRates(words)
    r, n = pr.rates("CAT", frozenset("T"))       # pattern __T: CAT x2, COT, CUT (not TAT: T__T)
    check(n == 4, "__T matches CAT twice, COT and CUT, and not TAT or DOG")
    check(abs(r[N._CODE["A"]] - 0.5) < 1e-12, "A's rate under __T counts CAT's two occurrences")
    r, n = pr.rates("CAT", frozenset("CD"))      # C__: DOG is D__, a called letter but a different one
    check(n == 4, "with C and D called, C__ matches the C words and not DOG (D__)")
    r, n = pr.rates("TAT", frozenset("T"))
    check(n == 1, "T_T is TAT alone")
    r, n = pr.rates("IT'S", frozenset())
    check(n == 2, "an apostrophe is part of the shape: IT'S and HE'S")
    ref = make_reference(words)
    for called in ("", "T", "TA", "TX", "CTZ"):
        c = frozenset(called)
        check(pr.best_letter(["CAT", "DOG"], c, N.LETTERS) == ref(["CAT", "DOG"], c, string.ascii_uppercase),
              f"same choice as the notebook with {called or 'nothing'} called")


def fallback():
    print("fallback: a pattern no puzzle word has")
    words = ["CAT", "COT", "DOG"]
    # B_T matches nothing in `words`; in the fallback, BAT (weight 3) and BIT (weight 1) match,
    # BUG does not (B__ with T called: its third letter is not T), and BOAT is another shape
    fb = {"BAT": 3, "BIT": 1, "BUG": 5, "BOAT": 7}
    plain = N.PatternRates(words)
    try:
        plain.rates("BUT", frozenset("BT"))
        raised = False
    except N.NoHistory:
        raised = True
    check(raised, "without a fallback, an unseen pattern still raises NoHistory")
    pr = N.PatternRates(words, fallback=fb)
    r, n = pr.rates("BUT", frozenset("BT"))
    check(n == 0, "a fallback rate reports no puzzle words with the pattern")
    check(abs(r[N._CODE["A"]] - 0.75) < 1e-12 and abs(r[N._CODE["I"]] - 0.25) < 1e-12,
          "the fallback's rates weight BAT 3 to BIT's 1, leaving out BUG and BOAT")
    check(pr.fallback_used == {("BUT", frozenset("BT"))}, "fallback_used records the lookup")
    r, n = pr.rates("CAT", frozenset("T"))
    check(n == 2 and not (pr.fallback_used - {("BUT", frozenset("BT"))}),
          "a pattern the puzzles have still uses the puzzles, not the fallback")
    r, _ = pr.rates("BUT", frozenset("BTZ"))
    check(abs(r[N._CODE["A"]] - 0.75) < 1e-12, "Z called and not shown: BAT and BIT still match B_T")
    try:
        pr.rates("BUT", frozenset("BTAI"))
        raised = False
    except N.NoHistory:
        raised = True
    check(raised, "with A and I called too, nothing in either list matches: NoHistory")


def real(n_puzzles):
    print(f"real puzzles: whole games, {n_puzzles} puzzles, from every letter and from consonants")
    from load import load_regular_calls
    from bonus_analysis import answer_words
    calls = load_regular_calls()
    answers = (calls[~calls['final_spin']].drop_duplicates(['episode_id', 'round_label'])['answer']
               .str.upper())
    all_words = [w for a in answers for w in answer_words(a) or []]
    pr = N.PatternRates(all_words)
    ref = make_reference(all_words)
    step = max(1, len(answers) // n_puzzles)
    choices = 0
    for a in list(answers)[::step][:n_puzzles]:
        words = [w for w in answer_words(a) or [] if letter_set(w)]
        present = set().union(*map(letter_set, words))
        for first in (N.LETTERS, N.CONSONANTS):
            called = set()
            while not present <= called:
                allowed = first if not called else N.LETTERS
                fast = pr.best_letter(words, frozenset(called), allowed)
                slow = ref(words, frozenset(called), allowed)
                assert fast == slow, (a, sorted(called), fast, slow)
                choices += 1
                called.add(fast[0])
    check(choices > 0, f"{choices:,} choices in whole games all match the notebook exactly")


if __name__ == "__main__":
    synthetic()
    fallback()
    real(int(sys.argv[1]) if len(sys.argv) > 1 else 40)
    print(f"\n{len(OK)} checks passed")
