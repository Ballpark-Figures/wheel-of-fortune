# What the strategy analysis needs, and whether we have it

Written late, and that is the point of it. Nine validation gates were built before
anyone checked the corpus against the questions it exists to answer. Every gate tests
whether the extraction is **faithful**; none tests whether it is **sufficient**. Those
are different properties, and the second decides whether the corpus was worth building.

The cost of skipping this was concrete: the game's **risk structure** — what a player
stands to lose on a spin, the single most important quantity in any strategy model —
was neither documented nor extracted until day three, and was found because the user
watched a Pat Sajak clip, not because anything here noticed.

`python3 math/check.py sufficiency` measures the table below. Re-run it after any schema
change.

## The decision state

A strategy model asks, at each call: *given what this player could see and stood to
lose, was this the right move?* That needs six things.

| the model needs | have it | source |
|---|---|---|
| the board as the player saw it | **98.3%** | answer + prior hits, replayed |
| which letters were already gone | **100%** | the call sequence |
| who was acting | **99.7%** | `player`, verified by G4/G5 |
| what they did and how it went | **100%** | `outcome` |
| money at risk at that moment | **72.0%** | prior calls in the round |
| what the wheel showed | **84% of spins** | `landed_on` |
| tokens the player held | derivable | `wedge` / `token_used` + RULES.md, checked by G9 |

Measured on the representative batch; `landed_on` runs 78–88% across all four.

## The two real gaps

**1. Money at risk is known for 72% of calls, not all.** A call carrying a wedge whose
cash the recap never writes — a prize, gift tag, Jackpot, Wild Card, Top Dollar — makes
every LATER call in that round unpriced. It is a property of the source, not of the
extraction: the recapper simply does not state those figures. Analyses that need an
exact stake should filter to priced rounds; analyses of *decisions* can often use the
board and letters alone.

**2. The wheel LAYOUT is missing, and this one is structural.**
`math/data/shared/wheel_spaces.json` records which VALUES each era's wheel carried. It
does not record **how many wedges carry each value**, nor where the Bankrupts and Lose
a Turn sit. So:

- `P(landing on $900)` is not computable — a value on two wedges is twice as likely as
  one on a single wedge.
- `P(Bankrupt)` per spin is not computable, which is the denominator of every
  risk calculation in the game.
- Expected value of a spin is therefore not computable from first principles.

What IS computable without it is the *empirical* distribution — how often spins actually
landed on each value, across 6,394 episodes — which for most questions is the better
number anyway, since it reflects the real wheel including era changes. The layout is
needed only for questions about the wheel's design rather than about play.

**Fix, if wanted:** the per-season wheel layouts on the WoF History Wiki
(`Category:Wheel Layouts`) give position-by-position arrangements. That is a
transcription job, not a parsing one, and it needs a browser — the site returns HTTP 402
to this fetcher.

## Questions that are fully supported today

- Which letters players call, in what order, and how that varies by board state
- Miss rates per letter, per position, per era — **miss recall is 100%** against the
  independent penalty box
- Solve-attempt timing: when players go for it, and whether they were right to
- Vowel-purchase behaviour, at a known flat $250
- Who solves, and rotation effects — G5 rotation-consistent at 100%
- Bankrupt exposure in ROUND-money terms, for priced rounds
- Token strategy: collection, retention, and loss, now that RULES.md distinguishes the
  three tokens and G9 checks provenance

## Questions that need care

- **Anything summing money across a round** must apply `value_form` (RULE 1) and must
  treat `at_risk` figures as risk rather than winnings. Getting this wrong was a real
  bug twice.
- **Anything about what a player "had"** must respect the three tiers in RULES.md:
  banked cash is safe forever, round winnings are at risk until somebody solves, and
  held tokens are strippable all game.
- **Crossword rounds** have a word SET, not an answer, and their counts are board-CELL
  counts. Roughly 8% of them are unextractable outright.
