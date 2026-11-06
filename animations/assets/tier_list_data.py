"""Scene 05's numbers: the greedy strategy played on TRYING MY LUCK (05b-d), and the
Wheel of Fortune tier list (05f-j).

Every value comes from math/next_letter.py over letter_tiers.ipynb's puzzles:
load.load_regular_calls(), final-spin puzzles set aside, no date filter, one answer per
(episode, round) -- first_guess.puzzle_answers, the same set as scenes 03 and 04. The
build checks it is the notebook's set (its printed 18,586 puzzles, 81,469 words).

  greedy -- the puzzle, then one entry per call: every allowed, uncalled letter's chance
            of being in the puzzle (PatternRates.chances, the numbers best_letter ranks
            by), each split into one part per word (PatternRates.parts, 03's stacked
            bars), the letter called and whether it is in the puzzle. The first call is
            from the consonants, every later one from all 26 (the notebook's "Consonant
            first" version); it runs until every letter of the puzzle is up (the user's
            call, 2026-11-06), past the point next_letter.play_order stops choosing.
  tiers  -- the consonant-first tier ORDER (greedy_tier_order over the notebook's saved
            play orders), cut where the user said (2026-11-06): CUTS below names the
            last letter of each tier. The order is computed; the cuts are editorial.

Run it to refresh the cache (needs math/'s local data):
    .venv/bin/python animations/assets/tier_list_data.py

Or try candidate puzzles, writing nothing: each one's calls in order, a missed letter in
brackets, and how many it misses (the same greedy as 05b-d):
    .venv/bin/python animations/assets/tier_list_data.py --try "PHRASE ONE" "PHRASE TWO"
"""
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
MATH = HERE.parent.parent / "math"
CACHE = HERE / "tier_list_cache.json"

PUZZLE = "TRYING MY LUCK"           # the user's (2026-11-06, in place of the script's
                                    # BEATING THE ODDS: a puzzle with a miss)
LINES = "TRYING\nMY LUCK"           # on the board in 2 lines (the user)
CATEGORY = "WHAT ARE YOU DOING?"   # the user's (2026-11-06; the script said PHRASE)
NOTEBOOK_SIZE = (18586, 81469)      # letter_tiers.ipynb's printed puzzles, words

# The user's cuts (2026-11-06): the LAST letter of each tier, top to bottom (V moved up
# into LOW▲ the same day, so LOW is two tiers again).
CUTS = ["E", "I", "O", "D", "F", "V", "Q"]
NAMES = [("TOP", None), ("HIGH", "up"), ("HIGH", "down"), ("MID", "up"), ("MID", "down"),
         ("LOW", "up"), ("LOW", "down")]


def puzzle_rates():
    """(PatternRates, answers) over letter_tiers.ipynb's puzzles, checked to be its set."""
    sys.path.insert(0, str(MATH))
    import first_guess as fg
    import next_letter as N
    from bonus_analysis import answer_words
    from load import load_regular_calls

    calls = load_regular_calls()
    answers = fg.puzzle_answers(calls[~calls["final_spin"]]).tolist()
    all_words = [w for a in answers for w in answer_words(a) or []]
    assert (len(answers), len(all_words)) == NOTEBOOK_SIZE, (len(answers), len(all_words))
    return N.PatternRates(all_words), answers


def greedy(rates, puzzle):
    """05b-d's greedy on `puzzle`, to a full board: one entry per call (see the module
    docstring), and the puzzle's words."""
    import next_letter as N
    from bonus_analysis import answer_words

    words = answer_words(puzzle)
    present = set().union(*map(N.letter_set, words))
    called, steps = [], []
    while not present <= set(called):
        allowed = N.CONSONANTS if not called else N.LETTERS
        ch = rates.chances(words, frozenset(called), allowed)
        parts = rates.parts(words, frozenset(called), allowed)
        assert all(abs(sum(parts[l]) - ch[l]) < 1e-9 for l in ch), "parts do not sum"
        pick, tie, _ = rates.best_letter(words, frozenset(called), allowed)
        assert pick == max(ch, key=lambda l: (ch[l], -ord(l))), (pick, ch)
        steps.append({"called_before": "".join(called), "chances": ch, "parts": parts,
                      "pick": pick, "tie": tie, "hit": pick in present})
        called.append(pick)
    return steps, words


def build():
    rates, answers = puzzle_rates()
    import next_letter as N

    # 05b-d: the greedy, to a full board
    steps, words = greedy(rates, PUZZLE)

    # 05e on: the tier order, cut
    versions = {"Any letter first": N.LETTERS, "Consonant first": N.CONSONANTS}
    plays = N.cached_plays(answers, rates, versions, MATH / "data" / "local" / "letter_tiers")
    orders, occs, _ = plays["Consonant first"]
    order = "".join(r["added"] for r in N.greedy_tier_order(orders, occs, verbose=False))
    tiers, i = [], 0
    for cut in CUTS:
        j = order.index(cut) + 1
        assert j > i, f"cut {cut} is above the tier before it"
        tiers.append(order[i:j])
        i = j
    assert i == 26, "the cuts leave letters out"

    out = {"greedy": {"puzzle": PUZZLE, "lines": LINES, "category": CATEGORY,
                      "words": words, "steps": steps},
           "tiers": {"order": order, "letters": tiers, "names": NAMES}}
    CACHE.write_text(json.dumps(out, indent=1))
    return out


def load():
    d = json.loads(CACHE.read_text())
    d["tiers"]["names"] = [tuple(n) for n in d["tiers"]["names"]]
    return d


def try_puzzles(puzzles):
    """Print each puzzle's greedy calls (a miss in brackets) and its miss count. A puzzle
    whose board reaches a pattern no past word has (next_letter.NoHistory) is reported
    with where it stopped, and the next one is tried."""
    rates, _ = puzzle_rates()          # first: it puts math/ on the path
    import next_letter as N
    for puzzle in puzzles:
        try:
            steps, _ = greedy(rates, puzzle.upper())
        except N.NoHistory as e:
            print(f"{puzzle.upper():<32} stops: {e}")
            continue
        calls = " ".join(s["pick"] if s["hit"] else f"[{s['pick']}]" for s in steps)
        misses = sum(not s["hit"] for s in steps)
        print(f"{puzzle.upper():<32} {misses} miss{'es' if misses != 1 else ''}   {calls}")


if __name__ == "__main__":
    if sys.argv[1:2] == ["--try"]:
        try_puzzles(sys.argv[2:])
        sys.exit()
    d = build()
    for s in d["greedy"]["steps"]:
        top = sorted(s["chances"].items(), key=lambda kv: -kv[1])[:10]
        print(f"{s['called_before'] or '-':>12} -> {s['pick']} ({'hit' if s['hit'] else 'miss'})"
              f"{' TIE' if s['tie'] else ''}  " + " ".join(f"{l}{100 * p:.0f}" for l, p in top))
    print("order:", d["tiers"]["order"])
    for (w, a), t in zip(d["tiers"]["names"], d["tiers"]["letters"]):
        print(f"  {w} {a or '':6} {t}")
