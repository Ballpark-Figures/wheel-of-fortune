# Wheel layouts, S1-S44

`spaces.csv` lists the wheel's default spaces, one row per (season, round, position):
24 positions for each of Rounds 1-4 in every syndicated season from S1 (1983) to S44.
It is built by `math/build_wheel_layouts.py`, which documents every rule it applies.

## Columns
- `value`: a dollar amount, or a word (`BANKRUPT`, `LOSE A TURN`, `FREE SPIN`,
  `FREE PLAY`, `JACKPOT`, `BIG MONEY`), or a split space's thirds
  (`BANKRUPT/ONE MILLION/BANKRUPT`, `BANKRUPT/10000/BANKRUPT`).
- `kind`: `cash` for an ordinary dollar space (top dollar included); `mystery` and
  `express` for those wedges, whose `value` is the $1,000 (or $500) printed on their
  front; `special` for everything else. A token lying on a cash space (Free Spin, Wild
  Card, ½ Car, Surprise) leaves it `cash`, with the token in `overlay`.
- `base_value`: the DEFAULT value, underneath any special wedge: a cash space's own value;
  for a Mystery, Express, Jackpot, Big Money or Million-Dollar wedge, the same space in
  another drawing of the era where nothing covers it (`base_source` names it); blank
  where nothing cash is underneath (BANKRUPT, LOSE A TURN, a Free Spin or Free Play
  space, and the $10,000 wedge, which sat on a BANKRUPT). Scene 93's histogram counts
  this column.
- `diagram`: which drawing the row comes from. `coverage`: `diagram` (drawn for that
  season), `carried` (no drawing; the round's previous one is used), `round3_wheel`
  (S2-S5 Round 4 uses the season's Round 3 wheel), or `user_S44_wheel`.
  `reading`: `agreed`, `ruled`, `one_reader`, or `filled_from`.

## Sources
- **The diagrams**: Twilight Sparkle's Retro Media Library, "History of Wheel of
  Fortune" (retromedialibrary.fandom.com, CC-BY-SA): 83 distinct fan drawings, one per
  round per era, 1983 to "2015-present". The images are in
  `math/data/local/wheel_layouts/images/` (gitignored, 109 MB). Credit the page if any
  of this is published.
- **Every diagram was read twice**, independently (`readings/A`, `readings/B`). The two
  readings agreed on 1,964 of 1,992 spaces. The other 28 (mostly 6 vs 9 on the
  upside-down lower half) were settled by turning the space upright.
- **S39-S44**: the History Wiki's Season 39 page (Free Play replaced by a yellow $850),
  and the user's transcription of the S44 Round 1 wheel (`math/RULES.md`).

## Checks it passes
- The page's own text lists of the S1, S14 and S17 Round 1 wheels match the table, 24
  of 24 spaces each (S14's after reading the Surprise tag as the $400 it covers).
- Every cash value falls within the History Wiki *Cash wedges* eras
  (`math/build_wheel_spaces.py`), apart from S1's $100 and $175, which predate that
  page's $150 minimum.

## Known gaps and guesses
- **No drawings for** Rounds 1-2 in S18-S20 or Round 3 in S21, or
  Round 4 in S2-S5 (that season's Round 3 wheel).
- **"2015-present" is read as S33-S38.** The Season Changes sections of S37 and S38
  list no wheel change.
- **Every round from S39 is the user's S44 wheel** (`animations/assets/wheel.py`). It
  differs from the 2015 drawings in two spaces: Free Play is $850 (S39, documented) and
  the yellow $600 is $900.
- **Settled from landing frequencies** (stated cash landings per value, relative to the
  single $800; `coverage` starts `landings`): the yellow $900 arrived in **S37**, and
  Rounds 1-2 in **S20** use the S21-era drawings, which fit S20's landings better.
- **The landings also corrected the S44 wheel** (2026-10-26, confirmed by the user): the
  light-blue space between the red $700 and the orange $650 is $600, not $500. Contestants
  landed on $600 about three times as often as on the $800 from S37 to S44, i.e. three
  $600 spaces; the scene's wheel had two.
- **S18-S19, Rounds 1-2, are known to be imperfect**: carried from S17, but landings show
  the $1,000 and one $900 gone from Round 1 (one $500 and one $900 from Round 2), and
  cannot say what replaced them.
- **Mid-season changes are not modelled**: each era's drawing applies to the whole of
  every season it covers.
- **Cardboard is incomplete**: only what the drawings show. Theme-week wedges are not
  included.
