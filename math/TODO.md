# Wheel of Fortune — data pipeline plan

Two separate deliverables, two different data problems:

1. **Answer corpus** — every puzzle answer we can get, as far back as possible,
   split by round type (wheel / rapid-fire / bonus). Feeds word + letter analysis.
2. **Guess-sequence corpus** — for as many puzzles as possible, the ordered letter
   calls with outcomes. Does not need to be complete *across* puzzles, but every
   puzzle we keep must be **complete within itself**. Feeds player-strategy analysis.

---

## Sources (researched 2026-09-21)

| Source | Gives | Access | Status |
|---|---|---|---|
| **andynwof.wordpress.com** | Both. ~7,000 episode recaps, S12 (1994) to S44 (now), with ordered letter calls, wheel values, hit counts, board state at solve, penalty box, bonus-round letter picks | **Public WordPress.com REST API** — no wall | PRIMARY |
| **WoF Puzzle Compendium** (buyavowel / Google Sites) | Answers only, S1 forward + daytime + international, 52k+ puzzles | buyavowel is behind a **proof-of-work + headless-detection** challenge; Google Sites mirror **requires sign-in** | BLOCKED — see decision D1 |
| **Bonus Puzzle Compendium** (Angelfire) | Bonus answers **+ the letters the contestant picked**. Schema: `DATE / CATEGORY / PUZZLE / LETTERS / PRIZE / WIN / COMMENTS` | **Site is DEAD** — Lycos shut Angelfire down April 2026 and purged user content. Recovered from the **Wayback Machine**: 183 month pages, 24 years, all ten broadcast months (Sept–June) for 2002–2015 | RECOVERED |
| **Internet Archive** | ~907 WoF video items, full episodes 1988+ | Open | Fallback / spot-check only |

### Why andynwof carries most of the weight

**Measured** over the full 8,944-post corpus (`math/data/shared/andynwof_coverage.json`):

- **6,394 syndicated episode recaps**, and **every season S12 through S44 has 182–199
  of them** against a 195-episode season — i.e. essentially every episode, 33 seasons
  running. S10/S11 partial.
- **99%** of those recaps split cleanly into rounds.
- **39,158 rounds**: 18,476 wheel, 10,726 rapid-fire, 6,132 bonus, 3,824 speed-up.
- **105,333 board states** captured verbatim.
- Separate corpora alongside: 1,012 Daytime, 150 Celebrity, 94 UK, 61 Aussie,
  17 Wheel 2000 (see decision D2 — do not mix these in without tagging).

Format is stable across the whole range — a 1995 Retro Recap and a 2026 live recap
use the same schema.

### Round taxonomy (matters for the three-way split)

- **Wheel rounds** — `Round N`, `Mystery Round`, `PP/Express Round`, `Prize Puzzle`,
  `Speed-Up`. Present in every era.
- **Rapid-fire** — toss-ups only exist from **S18 (2000)**; replaced in **S44 (2026)**
  by `Fortune Frenzy` (30s, solve as many as you can). Pre-S18 episodes have none.
- **Bonus** — `Bonus Round`, every era.

Andy labels these explicitly, so the split falls out of the parse.

---

## The completeness gate (the core idea)

Each recap carries **two independent internal cross-checks**. A puzzle is kept only
if it passes both; anything else is dropped rather than silently polluting the set.

1. **Board reconstruction.** Apply the parsed call list to the answer; compare to the
   board state the recap prints at the moment of the solve. Hand-verified on two
   puzzles 31 years apart — exact match both times.
2. **Penalty box.** The recap's own table independently enumerates every dud,
   Lose-a-Turn, Bankrupt and DQ per round per player. Must agree with the parse.

Consequence: parse recall can be mediocre and the surviving set is still trustworthy.
Precision is what the gate buys; recall is just corpus size.

---

## To-do

### Phase 1 — corpus (no interpretation)
- [x] Confirm the WP.com REST API serves full post content with pagination
- [x] Map season coverage from the category index
- [x] Verify format stability on a 1995 retro recap vs a 2026 live recap
- [x] Fetch all posts to `math/data/local/andynwof/` — 8,944 posts, 90 pages, 193s
- [x] Classify posts: syndicated / daytime / celebrity / UK / aussie / wheel2000 / non-recap
- [x] Record per-season recap counts (coverage table, committed)

### Phase 2 — structural parse (deterministic, cheap)
- [x] Split each recap into rounds by label; tag round type
- [x] Extract board-state blocks (both text form and the newer one-glyph-per-cell
      HTML table form). **Answers** still to do — for a partially-revealed board the
      answer is in the prose, which is Phase 3 territory
- [x] Extract the penalty-box table (HTML form)
- [x] ~~Parse the **text form** of the penalty box~~ — **VOID, the premise was wrong.**
      Measured across all 6,394 recaps: 1,982 have it as a table, **1 has it as text**,
      4,411 have none at all. The penalty box is an ERA FEATURE (always in S40–S44,
      scattered in S12–S25 and S39), not a rendering variation. So the gate's second
      check has a hard ceiling of **31% of recaps**. The primary check (board
      reconstruction) is unaffected.
- [x] Extract bonus-round letter picks — **4,664 accepted and validated** (72% of
      recaps), S10–S44, air dates 1992–2026 (`extract_bonus_picks.py`). The prose
      token is never trusted on its own; it must satisfy the invariant *every letter
      revealed on a bonus board comes from RSTLNE plus the pick*. 13% ambiguous and
      7% no-candidate-explains-board are rejected, not guessed.
- [x] **Fix: `date` was the POST date, not the episode AIR date.** A Retro Recap of a
      1995 episode written in 2023 was labelled 2023, which silently mislabels the era
      of every retro recap and breaks any join. Air date now parsed from the title
      (`recap_parse.episode_date`); records carry both `posted` and `air_date`.
- [x] **Cross-check the two independent bonus sources** (`crosscheck_bonus.py`) —
      1,377 overlapping bonus rounds, **90.7% exact agreement on the pick**. This is
      external validation by two different transcribers, decades apart, and is far
      stronger evidence than either source's internal consistency.
- [ ] Work the 128 cross-check disagreements: 11 are consecutive-date SWAPS (one
      source's rows shifted by one against the dates), 3 are the known Angelfire
      LETTERS-column residue, **114 unexplained**. Spread evenly across years, so it
      is not an era-quality problem. Each one localises a real defect somewhere.
- [ ] Recover some of the 20% rejected picks by using the pre/post board DIFF to
      disambiguate, instead of rejecting when several candidates fit
- [x] Coverage report -> `math/data/shared/andynwof_coverage.json`

### Phase 3 — call sequences (needs an LLM; costs money — get sign-off first)
- [ ] Prompt + schema for extracting ordered calls per contestant per round
- [ ] Run the gate; measure pass rate on a few hundred hand-checkable recaps
- [ ] Full run only after the pass rate is known and approved

### Phase 4 — answer corpus depth
- [ ] Decide the Compendium route (D1)
- [x] ~~Verify the Angelfire bonus compendium is still live~~ — it is DEAD; recovered
      183 month pages from the Wayback Machine instead
- [x] Recover the bonus compendium — **183 of 183 pages, zero failures**
- [x] Parse them into rows (`parse_bonus.py`) — **2,265 bonus rounds, 2,092 with the
      contestant's letter pick**, 1988-2016. Dense 2003-2015 (roughly a full season
      each year). Committed to `math/data/shared/bonus_rounds.csv`.
- [x] Fix the row misalignment — the CATEGORY cell is simply *omitted* on some rows,
      collapsing everything left by one. Anchoring on the letter-pick cell (spaced
      single letters, the one unmistakable column) and padding the category slot
      repairs **244 rows** and drops flagged rows from **172 to 7**.
- [ ] Residual: 8 flagged rows of 2,265 — the LETTERS cell is missing entirely so a
      prize name lands in it (1990, 1994, 1996, 2014). Flagged, not dropped.
- [ ] Residual: `prize` / `win` / `comments` still drift by one on rows lacking a
      comments cell. Same anchoring trick should work; no anchor identified yet.
- [x] **Established the free-RSTLNE date from the data: 1988-10-03.** Web sources gave
      only "1988". The data pins it: last six-letter pick 1988-09-30, first four-letter
      pick 1988-10-03 (the Season 6 premiere Monday). `parse_bonus.RSTLNE_FREE_FROM`
      now gates the rule by date, so pre-freebie picks are no longer flagged.
      Flagged rows: **172 originally, now 8** of 2,265.
- [x] Note: the data already captures **Wild Card extra letters** — a 5th letter
      trailing the pick (`H C D O   P`). Do not discard it as noise.

---

## Open decisions (mine to raise, the user's to make)

- **D1 — Compendium access.** buyavowel serves a proof-of-work challenge with
  headless-browser detection; the Google Sites mirror requires a Google sign-in.
  Neither was worked around. Options: (a) ask Wayoshi / Guint Brown for an export —
  they built a Discord search bot, so structured data exists; (b) sign in to Google
  Sites manually; (c) skip it and rely on andynwof, accepting S12 as the floor.
  **Recommendation: (a).** A fan project asking a fan project.
- **D2 — scope.** Syndicated only, or also Daytime / Celebrity / UK / Aussie?
  Different formats and rule sets; mixing them would contaminate strategy analysis
  unless tagged and segmented.
- **D3 — LLM spend** for Phase 3.

## Caveats to carry forward

- One person's transcription. The gate catches a lot, not everything.
- Main-round calls are grouped **per contestant turn-run**, not strictly interleaved
  across players. Speed-Up rounds *are* strictly interleaved. For "what did this
  player call given this board," the grouping is the right unit anyway.
- Board state is printed at the **moment of the solve**; intermediate states are
  reconstructed from the call sequence — which is exactly what the gate verifies.
- Andy writes misses whimsically ("R for rats", "P for phooey", "baffling K call"),
  which is why Phase 3 needs an LLM rather than regex.
- Credit the source in anything published.
