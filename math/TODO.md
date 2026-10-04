## PRIORITIES AFTER THE FIRST 320 EPISODES (2026-10-04) — WRITTEN DOWN BECAUSE IT WAS THE ONE THING ONLY A CONVERSATION HELD

Twelve shards filed roughly 70 claims on 2026-10-03/04 and every one is on disk, clustered by
`check.py claims` with its adjudication history. **What was NOT recoverable was the ranking**,
so here it is. The ordering is by what it buys, not by how interesting it is.

### FREE AND DETERMINISTIC — do all of this before spending a token on extraction

1. **FILL THE 183 MISSING TRIPLE TOSS-UP ANSWERS FROM THE COMPENDIUM.** 168 of 1,341 Triple
   Toss-Up rounds (12.5%) hold fewer than three answers in `answers.csv` — 153 have two, 15
   have one. **The Compendium has `TT1`, `TT2` and `TT3` for all 1,348 of its dates**, so
   every missing puzzle is joinable by the same date join `categories.py` already uses. This
   is the single biggest free win: toss-ups are the least-checked round type precisely because
   they have no money oracle, and an answer is what lets G1 and G6 run at all.
2. **CORRECT THE 6 ANSWERS THAT ARE A WRONG SOLVE.** `prose_matched_board` cannot tell a wrong
   solve from the real answer when both fit the board. Each one makes every letter gate fail a
   CORRECT extraction. The `ANSWER CONFLICT` note now names them when a reader disagrees; the
   fix is upstream in `answers.csv`.
3. **PRICE BIG MONEY AND RED-LETTER, now that both rules are published and in the spec.**
   `_WEDGE_CASH` still omits them, so 205 + 26 rounds stay unpriceable for no reason.
4. **CONFIRM OR KILL THE MULTIPLIER NOTATION HYPOTHESIS** — that a pre-S43 `xN multiplier` is
   a `$N00` space with the letter count as the multiplier. ONE round's arithmetic settles it;
   20 rounds depend on it, and it must not be priced on a pattern alone.
5. **Validate all 320 and run `check.py all`** at every batch boundary. Cheap, and it is the
   only thing that keeps the trust numbers honest as the corpus grows.

### RULE QUESTIONS THAT ARE REAL, ranked by how much they move
- **The S13 category bonus pays `$500`, not the series' `$1,000` — TWO INDEPENDENT SHARDS**
  (r04 ep62093, c11 ep56922), each pinned by standings. This is the strongest convergent
  claim in the batch and the series row should probably change.
- **The prize-wedge `~S29` boundary is wrong, and `~` was always the tell.** r03 showed a
  mid-S29 round where `$500`/letter is arithmetically impossible while confirming `$0` before
  and `$500` at S34. The boundary is likely S30, which would match the Wild Card's correction
  from S33 to S30.
- **The Jackpot `$500`-from-S24 half was settled on 2 observations and now has ~5**, all from
  shards (S24 exact, S25 twice, S30). `RULES.md` still carries it as an open question; it is
  closer to settled than that row admits.
- **A DECLINED Express landing still paid `$1,000`/consonant** (c13, count-2 close). Both the
  spec and `RULES.md` tie the money to CHOOSING to play. One clean observation, needs a second.
- **Nothing prices a Wild Card that is SPENT**, only one that is landed on. c15 found a round
  closing only if the spend pays the preceding spin per letter, with a `$0` landing confirmed
  in the same episode — so the two are demonstrably different quantities.

### SOURCE DEFECTS: A PATTERN, NOT A LIST
Individually these are shrugs; together they are a finding. **Boards drawn with the wrong cell
count turned up three times in eight episodes in one shard and repeatedly elsewhere** — a
transcription habit rather than isolated slips. Same for ledgers naming the wrong player
(`SOLE LaT: Sheila` against a narrated `David`) and impossible reveals (a letter lit at one
occurrence and blank at another). **They matter because each can convict a CORRECT extraction**,
which is why `board-typos`, `answer-vs-board` and `board-states` exist. Work them as clusters
through those reports, never one claim at a time.

### ALREADY ADJUDICATED — do not re-derive, and tell shards so
Gift tag (era-split, spec was stale and is now fixed), prize folding by wording (REFUTED,
cross-tab in `check.py prize-folding`), the stated `$1,000` floors at S20/S22 (known residual,
a stated figure always wins), `DOUBLE PLAY` (deliberately unpriced), MDW landing (`$0`,
confirmed twice). **Roughly a third of all contradictions ever filed are re-derivations of
settled values**, and the cause is almost always a doc that states a rule without its era
boundary.

### THE TWO DECISIONS THAT ARE THE USER'S
1. **Census or sample.** Both arms need ~554M fresh tokens against ~273M spent on the whole
   project to date. A ~1,000-episode sample is ~44M, with a 400-episode double-read subset for
   the toss-up agreement at about ±1%. The census only ever looked affordable because of a cost
   figure that was wrong by 40x.
2. **Whether the four Social Distancing fan games count as "the show."** Already dropped by
   default as `load.FAN_GAMES`, separate from the test recaps, so it is a flag either way.


## THE FULL RUN NEEDS ONE DESIGN DECISION: HOW MUCH OF IT IS READ TWICE (2026-10-03)

Settled in conversation: **the LLM will eventually read everything.** That has a consequence
for how effort should be spent, and I had it wrong.

**THE DETERMINISTIC HEURISTIC EXTRACTORS ARE SCAFFOLDING, NOT DATA.** The toss-up player
(roster intersection) and the Triple Toss-Up puzzle grouping (`group_boards` bucketing by
board LENGTH) are guesses from proximity and structure. Measuring their error rates — 3.5% on
the event count, 0.6% on the person — is useful only for deciding whether to trust them IN
THE MEANTIME. Polishing them is work on something being replaced. **Stop cross-checking them
and stop improving them.**

**THE INVARIANT-BACKED DETERMINISTIC WORK IS DIFFERENT AND SURVIVES**, because it is what
will CHECK the LLM rather than compete with it: the answer corpus (accepted only when the
printed board reproduces), the penalty-box ledger, the bonus pick arithmetic, the standings.
The line to hold is INVARIANT vs HEURISTIC, not deterministic vs LLM.

### What would check a full run, measured from the corpus

| check | unit | coverage | the oracle |
|---|---|---|---|
| G3/G4 misses | episode | **99.1%** | the recap's own DUDS ledger — unlocked 2026-10-03, was 31% |
| G8/G9 state & tokens | episode | 96.8% | the standings line |
| G1/G6 hits & counts | wheel round | 93.3% | the answer, via board reproduction |
| G2 turn transitions | wheel round | 100% | the wheel's own control rule |
| G7 money | wheel round | ~56% | a figure the recap printed |
| bonus picks | bonus round | 82.1% | the board arithmetic (blind to duds) |
| **toss-up buzzes** | toss-up round | **NONE** | **no invariant exists — a second LLM read is the only check** |

**Toss-ups are 14,975 rounds, 30.5% of the corpus, and nothing but LLM-vs-LLM agreement will
ever check them.** Two readers on the same episodes agreed 100% on letters over 17 rounds,
which is encouraging and is also a sample of 17.

### So the decision, and it is the user's

How many episodes does the full run read TWICE? The overlap sizes the precision of the only
toss-up check there will be:

| margin on the agreement rate | toss-up rounds needed | episodes double-read | share of 6,394 |
|---|---|---|---|
| ±2.0% | 234 | 100 | 1.6% |
| **±1.0%** | 936 | **400** | **6.3%** |
| ±0.5% | 3,746 | 1,599 | 25.0% |

**My recommendation is ±1%, i.e. ~400 episodes read twice, a 6.3% overlap.** The same overlap
simultaneously double-checks every other field, so its cost is shared rather than spent on
toss-ups alone — and without it the corpus ships with 30% of its rounds resting on one reading
and no way to say how good that reading is.

## TWO PROCESS HAZARDS A SHARD CAUGHT IN ME, NOT IN THE PIPELINE (2026-10-03)

**1. I EDITED `EXTRACTION_SPEC.md` AND `RULES.md` WHILE A TRIAL WAS RUNNING, AND THE DRIFT
GUARD CANNOT SEE IT.** A shard checked its own manifest and found the pinned spec hashes no
longer match the files on disk, while **all 16 task hashes verified intact** — so
`snapshot_run.py`'s guard, which keys on task hashes, PASSES while the spec the shards were
reading has moved underneath them. Six shards in that trial may have read up to three
different versions of the spec.

Nothing in that trial is known to be wrong because of it, and the edits were additive. But the
run is no longer reproducible against a single spec, and **a shard had to tell me that** —
which is the part worth fixing. Either hold spec edits until a trial lands, or have the guard
compare the spec hashes it already records and SAY when they differ.

**2. MY OWN SELECTOR MADE THE `arms.json` MISTAKE I HAD JUST CLAIMED TO FIX.** I told three
shards their episodes were team weeks. **None of the three was** — all S26 solo shows — so the
`team` field got no data and three episodes' targeting was wasted.

The cause is exactly the one the ledger's docstring warns about: I wrote `team_floor`'s strict
pattern as a regex over ROUND TEXT, and **`the [A-Z][a-z]+s` matched "the vowels" while `&`
matched "Spa & Salon Wish gift tag"**. A team week is named by its STANDINGS ROSTER and by
nothing else in a round, and I had already built and validated `is_team_episode` for exactly
that purpose EARLIER THE SAME DAY, then did not use it. Rules now carry an optional
`episode_filter` and `team_floor` uses that function; it now selects `Blasingames / Holzbergs
/ T & B` and `Ochsners / Peterses / Tabers` rather than three solo shows.

**The general lesson, and it is the one worth keeping: when a selector needs an EPISODE-level
fact, a round-level regex will find a lookalike rather than nothing.** A zero would have been
honest; a false positive spent a third of a trial.

## THE RULE COVERAGE LEDGER (2026-10-03) — PHASE 1 OF THE OVERNIGHT GOAL, DONE

`python3 math/check.py rule-coverage`. One row per rule, carrying how often the mechanic
fires corpus-wide, how many extracted rounds EXERCISE it, how many DISCRIMINATE it (the
arithmetic closes as wired and FAILS under the competing reading), the seasons that
discriminating evidence spans, and a verdict. **This exists because "the rules held" and "the
rules are covered" are different claims**, and conflating them is what made a readiness report
premature: SAME LETTER held in every trial for weeks on evidence drawn entirely from S38+.

### The verdicts as of tonight, over 28 rules

| verdict | n | which |
|---|---|---|
| **CONFIRMED** | 5 | mystery_face, ten_k, express, surprise, mdw |
| **ERA-SKEWED** | 3 | wild_card (S30), jackpot_letter (S24), free_spin (S25/S42) |
| UNTESTED | 1 | top_dollar — 125 rounds exercise it, **0 discriminate** |
| detector too narrow | 10 | candidate counts understated, no verdict blocked |
| no discriminator yet | 3 | same_letter, jackpot_pot, wc_bonus_consonant |
| prose-silent | 4 | the agent reads it off arithmetic; not a detector bug |
| PARKED (rare) | 1 | the S43 multiplier wedge, 5 rounds |

**THE THREE ERA-SKEWED ROWS ARE THE HEADLINE: they are the SAME LETTER failure mode in three
more rules**, each with plenty of discriminating cases and all of them on one side of a
boundary. The floor of 20 corpus rounds parks exactly ONE rule, so coverage is not being
narrowed to make the table look good.

### Four things it got wrong before it got them right, all worth keeping

1. **A detector must not share vocabulary with the pricing it checks**, so these read raw
   prose and never call `normalize_wedge`.
2. **A round-type rule keys on the LABEL, a mechanic rule on the PROSE.** `Triple Toss-Up` is
   in 1,349 round labels and 81 bodies; a body-only detector reports 39 and looks plausible.
3. **Known positives are harvested from the EXTRACTIONS, never from the detector** — a
   positive taken from the detector's own output is circular. The gate then CLASSIFIES rather
   than refuses, because an agent recording a mechanic the prose never names (`the residual
   here is exactly +$1,000`) is not a detector bug and must never be "fixed".
4. **Discrimination had to be forced through `wedge_cash`, not `_WEDGE_CASH`.** Several rules
   are explicit era branches that return before any table lookup, so patching the table left
   both readings identical and reported `gift_tag discrim eras S30-S40` — which reads exactly
   like the era skew the report exists to find. Fixing it moved gift_tag to 92 cases spanning
   S17-S40 and mystery_face from ERA-SKEWED to CONFIRMED.

### It found a real validator bug on its first run

**`is_team_episode` was unconditionally False, so the $2,000 team floor from S23 had never
been applied** — the helper reads the STANDINGS roster and the validator was calling it with
TASK rounds, which carry none. 663 episodes are team episodes by structure (10.4% of the
corpus, 4,975 rounds). Fixed from the structure file; currently INERT across all 746 team
rounds in the runs, so it ships with four tests instead.

**A key-by-key audit would NOT have found this.** The validator does not read a missing KEY
here, it calls a HELPER with an object lacking the key that helper needs — so the earlier
`rnd.get(...)` sweep reported the missing `prose` as the only member of its class. It was the
only member of the class I checked.

### The ledger SELECTS the trial, which retires `arms.json`

`--select N` emits fresh episodes (never extracted — note 6,377 episodes have TASK files but
only 1,099 have ever been extracted, so "has a task file" is not freshness) chosen by greedy
set cover over the unconfirmed rules, using each rule's STRICT pattern because an
over-generous selector is exactly what made `arms.json` useless. For an ERA-SKEWED rule the
target is the side of the boundary with NO evidence. **15 episodes cover all 21 unconfirmed
rules at 3+ apiece**, against a quota rather than one each, because CONFIRMED needs three.

## MYSTERY WEDGE FACE: THE FLAT READING IS EXCLUDED, 35 TO 0 (2026-10-03)

Investigating four unclaimed G7 failures where the MW over-credits, the obvious hypothesis was
that the face is a FLAT $1,000 for the landing rather than $1,000 PER LETTER — ep584 has a
declined flip on a 3-letter landing credited $3,000.

**Tested over all 192 MW rounds with a multi-letter landing, where the two readings differ:
35 close under PER-LETTER and fail under FLAT, and ZERO close under FLAT and fail under
per-letter.** 62 close under both and are evidence for neither.

So per-letter is right and the over-crediting has another cause. Worth recording for two
reasons: the hypothesis was mine and the data refused it, and it means `mystery_face`'s
CONFIRMED verdict is STRONGER than the ledger states — it beats the $500/letter era
alternative *and* the flat one. **A rule can have more than one competing reading and the
ledger tests only the one named in `ALT`.**

## THE `fix1` TRIAL (2026-10-03) — six shards, 79 episodes, and the four rule changes HELD

The trial existed to break the four era-boundary corrections and the three redesigned fields,
on 79 episodes none of them had seen. **All six shards reported, and not one claim was filed
against any of the four rules.** The confirmations, pooled:

| rule | confirmations | the decisive case |
|---|---|---|
| pot stated SEPARATELY | ~18 exact closes, both wordings | an S15 round where $12,150 of pot sits against a $100 round figure |
| Jackpot solved as the VERY NEXT action | ~26 instances, both directions, **zero defects** | several the OLD "same turn" wording would have convicted; one where the next action WAS a solve and was WRONG |
| floor does not reach a prize-taking solve | ~15, with negative controls | an ORDINARY round (no Prize Puzzle) paying $100 against an S17 $500 floor |
| pre-S30 gift tag = flat $1,000 | ~22 across S14-S29 | **six** tag letters paying $0 cash, which refutes per-letter outright rather than coinciding |

**Three fields were redesigned and all three fitted**, including every `category_bonus` state
and `flip: "lost"` keeping its hit — which one shard showed was *necessary*, since merging would
have deleted three board cells that the final board proves were lit.

### What the trial changed — and TWO of them were bugs in my own text

- **The floor exception's heading was too loose.** `THE SOLVER TAKES A PRIZE — ANY PRIZE` reads
  as covering a prize the solver merely HOLDS, and a shard found a solver paid the full floor
  while holding a prize won a round earlier. **The test is the prize taken ON THAT SOLVE.**
- **The Express section contradicted RULE 4.** It said to record a crash as `bankrupt`, NOT
  `miss` — one entry, DELETING a real miss, which is the headline metric. RULE 4 had always
  said two. RULE 4 wins.
- `prizes` is now a LIST with a five-value `state` (five of six shards hit the list; four
  raised the state, and one said outright that shards would diverge without a ruling).
- A bonus's `stake` is separate from whether it `paid`, after three shards filed the same gap.
- `second_puzzle` gives the unheaded PUZZLER a home, and **three shards independently pinned its
  payout at a flat $3,000** with a negative control (a missed Puzzler adding nothing).
- A buzz can `timeout`, which is not a wrong guess — it is nobody guessing.
- **The SAME LETTER bonus starts at S32**, the category at S28, and the notation question is
  closed. See RULES.md; a shard's S28 counter-case started it and was correct.

### THREE VALIDATOR BUGS THE TRIAL EXPOSED, all now fixed and tested

1. **A separate Jackpot pot made its own round n/a — 15 of 15, measured.** The pot entry fell
   into the per-player comparison, gave the player two kinds, failed the partition test and
   voided the round. **14 now close exactly**; the last is an unrelated documented case. And the
   validator no longer reads the POT'S WORDING at all: the agent already decided it, and the
   wordings do not end (five found, plus 119 corpus instances of a `for a $N pot` phrasing of
   which several are NEGATIVE — a pot FORFEITED, which no pattern separates from a win).
2. **A category bonus folded into the round figure failed G7 by exactly the bonus.** Worse than
   n/a: the residual is a round number, so `identity.py` reads it as a DROPPED CALL.
3. **A mistyped lowercase board cell lost its whole board line**, so a two-line toss-up board
   kept only its second half — and that half carries the reveal level a buzz is measured at.
4. **THE BIGGEST ONE, AND IT WAS INVISIBLE: a whole-episode run's rounds carry NO `prose`, so
   FOUR prose-dependent G7 rules were silently dead — in exactly the mode the full run uses.**
   A whole-episode task file gives the agent `episode_text` and each round only structural
   hints, while `_g7` reads `rnd.get("prose")` for the Jackpot pot, the house floor, the prize
   fold and `wedge_cash`'s prose argument. Measured: 4 of 36 runs have no round-level prose on
   ANY round (`era1`, `fix1`, `spec1`, `we1` — 2,377 rounds), and those four are precisely the
   whole-episode runs; every other run has it everywhere. Fixed by supplying the round's own
   body from `structure.ndjson`, which the validator already loads. **Deliberately NOT
   `episode_text`** — `house_minimum_applied` searching a whole episode would fire the floor
   for every round in it. G7 on fix1 went 81% to 86%, and G11 went from examining NOTHING to
   2 of 2, which is the known-positive proof since G11 has no other input.
5. **The prize fold now reads the agent's `prizes` list** rather than a round-level `worth $N`
   pattern whose own comment admitted it mis-attributes a worth "whenever the prize was
   somebody else's, or nobody's". Only `state: "won"` counts. This takes effect on the full
   run: today's results predate the field.

### The measured state of `fix1` after every fix

| gate | pass | of what it EXAMINES |
|---|---|---|
| G1 boards | 339/339 (100%) | 57% |
| G2 turns | 263/263 (100%) | 44% |
| G3 / G4 penalty box | 44/44, 116/116 (100%) | 100% |
| G6 hit counts (CALLS, not rounds) | 2618/2620 (99%) | 100% |
| **G7 money** | **281/326 (86%)** | **55%** |
| G12 value_form | 220/222 (99%) | 38% |

**Of G7's 35 genuine reconciliation failures, 21 are on episodes the extracting shard ITSELF
filed a claim on** — the system working rather than a money problem. Of the remaining 14, one
is off by exactly $1,000 and is the SL-bonus case a shard predicted outright before the rule
was wired; three large negatives ($9,000, $6,000, $5,000) are unfolded prize worths, which the
`prizes` wiring addresses on re-extraction.

## WHERE THIS LEAVES THE FULL RUN

**Six shards found no defect in any rule, and every gap they raised was an EXPRESSIVENESS limit
in a field rather than a wrong value** — which is the signal the rules have stopped moving. The
three validator bugs were found by the trial and are fixed; the remaining shard findings are
recorded above or in RULES.md.

**NEXT STEPS, in order:**

1. **`build_structure.py` needs re-running** for the lowercase-board-cell fix to reach the data.
   It is deterministic and costs no tokens, but it REWRITES `structure.ndjson`, which every
   existing run's task files were exported from — so it is a decision about run comparability,
   not a free refresh. The user's call.
2. **The full 6,377-episode run**, which is the user's spend decision and has always been.
3. Smaller items the shards raised that are recorded but not acted on: a player who bankrupts
   and RETURNS in the same round (the stated figures each cover only part of their calls); a
   solve figure that folds a prize worth, which a naive consumer will read as a defect; and the
   `arms.json` selector for the trial scaffolding, which three shards reported picks episodes
   with no category bonus at all.

## ~~RED LETTER PUZZLE: A SECOND "BOARD" THAT IS NOT A BOARD~~ — **MEASURED 2026-10-02 as `check.py board-states`**

Two shards independently flagged it, in S11 episodes. `RED LETTER PUZZLE` is an S10-S12 format
(25 rounds total: S10 ×3, S11 ×6, S12 ×12, then 4 strays at S23/S30/S35/S37 which are probably
the phrase used in prose). After the solve the solver is shown a SUBSET of the puzzle's letters
highlighted in red and must unscramble them into a word for **$1,000 more**.

**THE HAZARD IS NOT THE MECHANIC, IT IS THE DISPLAY.** The red-letter extract is printed in
board position and `find_board_blocks` therefore stores it as a second entry in
`board_states` — so read as a puzzle state it makes letters appear to UN-REVEAL themselves,
and a board-coverage gate would convict a correct round of a dozen unexplained reveals.

**ASKED AS THE GENERAL QUESTION INSTEAD, and it found more than the four classes.** The test
needs no vocabulary: successive boards in a single-puzzle round are the SAME puzzle filling in,
so they must share a CELL STRUCTURE — the same word lengths in the same order, differing only
in which cells are revealed. A round whose boards disagree on that is holding something else.

Over 10,097 single-puzzle rounds carrying two or more boards, **576 disagree**, and they sort
into five causes rather than one:

| n | cause | actionable? |
|---|---|---|
| 304 | a format that legitimately carries TWO puzzles (`PUZZLER`, the modern `$200K Toss-Up Bonus Round`, `RED LETTER`) | no — expected |
| 80 | the same, unlabelled, in the S16-S17 Puzzler era | no — expected |
| 78 | a board TYPO: one puzzle, word count intact, a cell or two adrift | `board-typos` territory |
| **65** | **TWO different puzzles under one round record** | **YES — read these** |
| 49 | a crossword grid, whose rows differ in length by nature | no — expected |

**Multi-puzzle round TYPES are excluded up front**, because a Triple Toss-Up or Fortune Frenzy
holding three puzzles is correct — 1,379 of them, which is why the naive version of this test
looks alarming at 1,958.

**The 65 are the absorption signature seen from the other side:** the splitter kept ONE round
where the page had two, so one record carries `SA_RINA _AR_ENTER ANTS` and `F_N C_M_S F_RST`
together. Still unread, and that is the remaining queue item — but it is now a named, counted,
reviewable set rather than four separate patches waiting to be written.

## ~~THE GIFT TAG VALUE IS SETTLED BUT NOT JOINED~~ — **DONE 2026-10-02, and the three blockers dissolved rather than being worked through**

**Value: `$1,000` of tag worth + `count` × a `$500` space.** Established by a count-3
discriminating case and a seven-case linear series, and independently confirmed since by the
`wedge-cash` shape test over every run: it explains **33 of 51** observations, with eleven at
EACH of counts 1, 2 and 3, against 17 for per-letter `$1,000` and 13 for flat.

**It is still deliberately absent from `_WEDGE_CASH`, and that is a decision, not an oversight.**
Three things stand in the way, and none of them is the value:

1. **The table cannot express the shape.** Every row is `(amount, mode, season)` with `mode` in
   `flat | per_letter`. This needs a third mode, `worth + count × space` — the same shape the
   ½-car plate and the named `$10K` need, so the mode is worth adding once for all three rather
   than three times.
2. **It would move gate behaviour on roughly 5,382 tag mentions.** Every one currently reads
   `unreconciled` and would start being priced. That is a large, one-way change to the money
   figures, and the corpus has 21 rounds blocked on it in the sampled runs alone.
3. **The 18 of 51 it does NOT explain need reading first.** Three of them are `$3,500` over
   three letters, which fits a **$2,000** tag worth rather than $1,000 — so the WORTH may itself
   vary, and fitting a second free parameter from 51 residuals is how an overfit becomes a rule.

**RESOLVED, and not by working through the list above — by one search.** The mechanic is
PUBLISHED: the tag is always worth $1,000, and it began awarding $500 per letter in September
2012, i.e. S30. So blocker 3 was the wrong question — the 18 unexplained observations are not
counter-examples to the value, they are rounds with a SECOND unpriced call pooling two payments
into one residual, plus the pre-S30 era where no per-letter cash existed at all. Blocker 1 was
real and is fixed: `_WEDGE_CASH` now has a `plate` mode, available to the ½-car plate and the
named `$10K` too. Blocker 2 was priced rather than feared: on tag-ONLY rounds at S30+, 53 of 65
figures close, 82% against 87% for G7 corpus-wide.

**What is genuinely still open is the $1,000 WORTH, not the $500 rate.** Eight of the twelve
remaining failures are exactly ±$1,000, four each way — the certificate folding into the stated
figure in some rounds and not others. That is the prize-folding question, which has its own
entry, and it is NOT fixed by dropping the worth: 53 of the 65 figures close with it.

**The lesson worth keeping: this was a published fact about the show, and we spent days fitting
residuals to it.** Before deriving a rule from the corpus, search for it.

## ~~A MYSTERY-WEDGE FLIP HAS NO FIELD~~ — **FIELD ADDED, AND THE REWARD IS ERA-DEPENDENT**
(2026-10-02)

**The field exists now: `flip` on the call, one of `declined | won | lost | null`.** See
EXTRACTION_SPEC. That removes the blocker named below — a winning flip and a declined face are
no longer indistinguishable, so the settled face value becomes attributable.

**AND THE OTHER HALF OF THE QUESTION IS ANSWERED, PUBLISHED.** What a won flip PAYS is era
dependent, which is why "a flip gives $10,000" was never safe to wire:

| era | a won flip pays |
|---|---|
| S20 to S22 | **a PRIZE in the $10,000 range** — *"frequently a compact car such as a Chevrolet Aveo, or $10,000 in credit to a merchant"* |
| **S23 onward** (from 2005-10-03) | **$10,000 CASH**, *"almost always"* — so an occasional prize remains |

Three shard observations land exactly on that: a **$14,070 Honda Civic DX** at S20, a **$10,000
amazon.com spree** at S21, and a **$13,210 Toyota Yaris** at S24 — the last inside the "almost
always" exception, which is why the published wording matters.

**Still NOT priced in `wedge_cash`, deliberately.** The field makes a flip visible; it does not
make the amount knowable, because before S23 the reward is a prize whose worth the recap states
separately, and after S23 it is usually but not always $10,000. The next step is a measurement
over rounds that now CARRY `flip: "won"`, which needs an extraction run under the new spec
rather than another guess.

### The original entry, kept because its reasoning is why this took so long



`EXTRACTION_SPEC.md` says only *"Mystery Wedge: $1,000 face, or a flip giving $10,000 or
BANKRUPT"*. It does not say whether the $10,000 is FLAT or per letter, whether it REPLACES the
$1,000 face or adds to it, or whether the letters also pay the space beneath. **And the call
schema has no field saying whether the contestant flipped at all** — which is the root problem,
because it means nothing downstream can tell the two cases apart.

`wedge_cash` therefore refuses to price a flip, and that refusal is correct and deliberate: an
earlier attempt invented $10,000 in ep468, where a single MW call closes to the dollar with the
wedge paying **$0** — not the face, not a flip. Its comment says exactly why: round-level prose
cannot say which call the flip belongs to, nor whether it won. **A settled VALUE is not an
ATTRIBUTABLE one.**

Reported independently by several shards of the 2026-10-01 run:

- **s16**: five rounds need $10,000 and one needs the $1,000 face, all shown with closing
  arithmetic, and *"nothing in the call schema distinguishes a Mystery Wedge the player FLIPPED
  from one whose $1,000 face they took, so a winning flip is undervalued by $9,000 per letter"*.
- **s15** (ep43563): the $10,000 appears to be **ADDITIVE** rather than a replacement — the
  stated $13,050 closes with it added and gives $12,800 if it replaces. One case.
- Many shards confirm the two settled halves: a DECLINED flip pays the $1,000 face per letter,
  and a BUSTED one pays $0 (the latter now also confirmed from the BANKRUPT TRASH ledger).

**The fix is a FIELD, not a rule**, and it is a schema change rather than a derivation: something
like `flip: "won" | "lost" | "declined"` on the call, which the prose states plainly every time
(*"and FLIPS...$$$"*, *"flips...oops"*, *"takes the $2K buyout"*). Then `wedge_cash` can price
the won case without guessing which call it belonged to.

**NOT DONE.** `snapshot_run.py` refuses a run whose task hashes have drifted, so a schema field
has to be added where it strands nothing already extracted, and the additive-vs-replacement
question rests on one round. Both want settling awake.

## THE HOUSE-MINIMUM TOP-UP IS OFTEN WRITTEN `a $N bonus`, AND THE FIGURE IS THE DELTA (2026-10-01)

`_FLOOR_STATED = re.compile(r"\$([\d,]+)K?\s*(?:house\s+)?minimum", re.I)` requires the literal
word **minimum**, so the recapper's commonest alternative is invisible to it. **Eight shards of
the 2026-10-01 run reported it independently**, with the same shape every time:

| round | calls | written | floor reached |
|---|---|---|---|
| 63427 | $600 | `a $400 bonus` | $1,000 |
| 68066 | $700 | `a $300 bonus` | $1,000 |
| 70289 | $950 | `a $50 bonus` | $1,000 |
| 31315 | $600 / $650 | `a $400 bonus` / `a $350 bonus` | $1,000 |
| 21613 | $650 | `a $350 bonus` | $1,000 |
| 13971 | $800 | `a $200 bonus` | $1,000 |
| 137512 | $900 | `a $100 bonus` | $1,000 |
| 43563 | $900 | `a $100 bonus` | $1,000 |

**THE TRAP, AND WHY THIS IS NOT A ONE-WORD REGEX FIX: the stated figure is the TOP-UP, not the
floor.** `_FLOOR_STATED` returns the figure it captures AS the floor, so adding `bonus` to that
pattern would make ep70289's floor $50 and ep63427's $400 — catastrophically wrong in a function
whose job is to decide whether a short solve was lifted. The correct reading is
`floor = priced calls + the stated bonus`, which has to be computed, not captured.

Every one of the eight confirms it independently: the sum is exactly $1,000 in all eight, and
each shard also checked it against the round's standings delta.

A second wording with no figure at all: ep31276's team-week Crossword applies a **$2,000 team
floor with no wording whatsoever**, so even a widened pattern cannot see it — that case needs
the era table plus the team-size rule that `_TEAM_MIN` already encodes, triggered by something
other than prose.

## WHAT THE REGEXES ARE STILL FOR — the three jobs, and only one survives (2026-10-01)

40 compiled patterns remain across `validate_extraction.py` and `recap_parse.py`. They do three
distinct jobs, and tonight measured all three.

**1. PARSE A STRUCTURED BLOCK, so the LLM can be CHECKED against it. KEEP.**
The `PENALTY BOX` table, the standings lines, the printed board strings. These are tabular, and
more importantly they are the ONLY reason the gates mean anything: a cross-check is worthless if
the same reader produces both sides. G1 (board), G3/G4 (penalty box) and G8 (standings) are all
independent precisely because a pattern, not the LLM, supplies the other half. **This is the job
regex should have.**

**2. SLICE THE DOCUMENT INTO ROUNDS. FAILING, and it is extraction wearing a parser's hat.**
`ROUND_PATTERNS` decides which rounds EXIST. It loses ~6% of bonus rounds outright (224 episodes
corpus-wide carry no bonus entry) and merges a round into its neighbour in roughly 20% of the
episodes shards looked at. Agents recover the lost rounds from the prose and the validator then
discards them on a label mismatch, so the data is extracted and thrown away.

**3. READ PROSE TO DECIDE A RULE OR A FORMAT. INDEFENSIBLE — every one failed tonight.**

| regex | the question it answers | measured 2026-10-01 |
|---|---|---|
| `_MW_FLIP` | did they flip the Mystery Wedge? | missed **611 of 1,456** flips (42%) |
| `_FLOOR_STATED` | what is the house floor? | blind to `a $N bonus`; **8 shards** reported it |
| `_HOUSE_MIN` | was the floor applied? | same blindness |
| `_TEAM_MIN` | is this a team week? | fires on **3 of ~500** team episodes |
| `_SU_RATE` | what is the speed-up rate? | misses `$1,650 a pop` |
| `_LEFT_BEHIND` | did the agent fabricate calls? | G11 has examined **0 of 993** rounds, ever |

Not one of these is checking the LLM. Each is **extracting a fact** — a flip, a floor, a format,
a rate — from the same prose the LLM is already reading, and reading better. They are category 3
pretending to be category 1, and that is why they fail silently: a pattern that matches nothing
returns the same answer as a fact that is absent.

**THE SINGLE FIX FOR ALL OF CATEGORY 3 IS THE SAME, and every "flag" queued above is an instance
of it: move the fact out of a prose pattern and into a FIELD the LLM fills.** `flip: won | lost |
declined`. `team: true`. `floor_topup: 400`. `speed_up_rate` already works this way, which is why
it is the one that mostly holds. The LLM states what the prose says; the arithmetic checks it;
the structured blocks remain the independent witness. Nothing in category 3 needs a better
pattern, and improving one is how the last several weeks were spent.

## TEAM / COUPLES / FAMILY WEEKS HAVE A DOUBLED HOUSE FLOOR AND WE DETECT IT 3 TIMES (2026-10-01)

**There are no CELEBRITY games in this corpus** — zero of 6,394 episodes carry "Celebrity" in
the title, and the 90 prose mentions are incidental (`CELEBRITY BIG BROTHER` as a puzzle answer,
"like on the celebrity version"). ABC's primetime *Celebrity Wheel of Fortune* is a different
show and was never fetched. So the celebrity ruleset is not a gap; it is out of scope.

**The format that IS here and DOES change a rule is the team week** — couples, families, best
friends, partners. The rule difference is real and already half-encoded: the house minimum is
**per TEAM**, so it doubles, which `house_floor` implements via `_TEAM_MIN` and `_TEAM_SIZE = 2`.

**But `_TEAM_MIN` is prose-keyed on the words "team minimum", and almost nothing says that.**
Measured over the corpus:

| | |
|---|---|
| episodes with team-shaped player labels (conservative detector) | **477 (7.5%)** |
| of those, prose naming a "team minimum" | **3** |

**And 477 is a FLOOR, not a count.** The detector catches `A & B:` labels and dominant plural
family surnames, and tested against 13 team weeks that extraction shards identified
independently it found only **8**. The misses use forms it does not model (eps 11986, 12067,
1609, 31276, 71619). So the true figure is plausibly 700-800 episodes, 11-13% of the corpus.

Two shards reported the consequence directly and discriminatingly:

- **ep152570** — a $2,000 team floor named ONLY by the standings, and discriminating, because
  $1,950 of calls already beats the solo floor.
- **ep31276** — a team-week Crossword applying a $2,000 team floor with **no wording at all**,
  so no prose pattern however widened can see it.

**The fix is not a better pattern, it is a round-level FORMAT FLAG.** Team-ness is a property of
the EPISODE, visible from the player labels, and it should be derived once in Phase 2 and carried
on the round — the same way `format` and `stake` are — rather than re-sniffed from prose by a
gate. Then `house_floor` consults a field instead of a regex, and the ~500-800 affected episodes
stop having their floors wrong by $1,000 whenever the recapper does not happen to use the word.

## TOP ITEM (2026-10-01): THE MISS ORACLE RUNS ON 31% OF THE CORPUS AND THE DATA IS IN 92%

**Misses are one important field among several — NOT the dominant one (user, 2026-10-02) — and the only INDEPENDENT check on them —
G3/G4, the penalty-box recall gates — cannot run on two thirds of the corpus.** Not because
the information is absent, but because `recap_parse.parse_penalty_box` reads only a TABLE
headed `PENALTY BOX`, while most eras print the same thing INLINE in each round's prose:
`DUDS: L (Amie), O (Lenny)`, `SOLE DUD`, `INSTA-DUD`, `AIRED DUDS`, `DUDS BEFORE FS`,
`SOLE DUD IN S-U`.

Measured over all 6,394 episodes:

| era | episodes | structured penalty box | inline DUD line |
|---|---|---|---|
| S10-S26 | 3,096 | 35.7% | 93.2% |
| **S27-S38** | **2,317** | **0.0%** | **99.1%** |
| S39-S44 | 981 | 89.3% | 74.1% |

### AND THE LEDGER IS NOT ALWAYS A COMPLETE LIST — which qualifies the recall figure
(found by two shards independently, 2026-10-02, and MEASURED)

**"My extracted misses equal the DUDS line" is only a completeness check when the DUDS line
is complete, and two of its headings say outright that it is not:**

| heading | occurrences | what it excludes |
|---|---|---|
| `AIRED DUDS` / `SOLE AIRED DUD` | **251**, across **265 episodes** | duds that were CUT from the broadcast |
| `NON-BANKRUPT DUDS` / `SOLE NON-BANKRUPT DUD` | **66** | duds that caused a Bankrupt |

That is **6.1% of the 4,338 ledger-bearing episodes** for the AIRED form alone, and those
rounds routinely carry a null-cycle marker too — the recapper is telling us calls are missing.
**So the 99.4% miss-recall figure is recall against a list that is itself partial in those
rounds**, and agreement there proves consistency rather than completeness. It does not make
the figure wrong; it makes it a statement about a smaller thing than it sounds like.

**The heading vocabulary is also wider than `reports/inline_duds.py` models.** Measured:
`DUDS` 6,105, `SOLE DUD` 4,929, `INSTA-DUD` 248, `AIRED DUDS` 184, `SOLE CRITICAL DUD` 124,
`SOLE AIRED DUD` 67, `SOLE DUD BEFORE FS` 48, `SOLE NON-BANKRUPT DUD` 40, `QUICK DUD` 38,
`DUDS IN S-U` 31, `DUDS BEFORE FS` 28, `SOLE DUD (BEFORE FS)` 28, `NON-BANKRUPT DUDS` 26,
`SOLE DUD OF THE ROUND` 21 — at least 14 forms. Any gate built on this must parse the
QUALIFIER as well as the letters, because `AIRED` and `NON-BANKRUPT` change what a match
MEANS.
| **total** | **6,394** | **31.0%** | **92.4%** |

**S27-S38 is 36% of the corpus with ZERO penalty boxes and a 99.1% inline rate.** So for
those 2,317 episodes every miss rests on the agent's reading alone, with no second witness —
on the one field the video is about. A wheel round is otherwise checked three ways (the board
reproduces, the money sums, the turn order holds); its MISSES are checked by G3/G4 and nothing
else, because a miss reveals no letter and so leaves no trace on the board.

This is an **IN THERE** gap in the gaps taxonomy: a parser change, no new extraction, no
tokens. Found by an extraction shard that noticed G3 and G4 examined **0 of its 124 rounds**
and went looking for why, then cross-checked its own misses against the inline lines by hand
and found them agreeing everywhere but one case.

**STEP 1 AND 2 ARE DONE AND UNWIRED** — `reports/inline_duds.py`, 2026-10-01. It parses all
nine inline shapes (`DUDS:`, `SOLE DUD`, `QUICK DUDS`, `AIRED DUDS`, `INSTA-DUD(S)`,
`CRITICAL DUD #N`, `NON-BANKRUPT DUDS`, a trailing aside after an em-dash, and the separate
`Lee: T (DUD)` call-line shape), passes a known-positive test for each, and passes a negative
test that `NO DUDS` yields nothing rather than a spurious pair. **It is wired to no gate.**

**AND THE PLANNED VALIDATION ROUTE DOES NOT EXIST — this is the useful finding.** The intent
was to check the inline reading against the structured `PENALTY BOX` table wherever both are
present, so the parser would be validated against something the pipeline already trusts.
Measured over 2,896 rounds where either source has duds:

| | rounds | |
|---|---|---|
| table has duds, inline finds none | **2,862** | **98.8%** |
| one is a subset of the other | 21 | 0.7% |
| exact agreement | 10 | 0.3% |
| conflict | 3 | 0.1% |

**The two formats are mutually exclusive per ROUND.** The recapper uses a table or he uses
inline lines; he does not do both for the same round, so there are only 31 rounds of genuine
overlap — far too few to validate a parser that has to serve 4,400 episodes. (The episode-level
counts look like they overlap because one episode can have a table for some rounds and inline
lines for others.)

**ONE GENUINE CROSS-VALIDATION DID TURN UP, from a different direction.** Shard s10 corrected
a prose letter in ep17818 Round 1 — the narration says *"the sole dud vowel of **I**"* — on the
grounds that the round's own ledger reads `SOLE DUD: O (Paula)` and that I occurs in the
answer. Run against that round, `inline_duds` returns exactly `[('O', 'Paula')]`. So the parser
produced the precise value an independent reader used to OVERRIDE the narration, in a case
where the two disagreed and the ledger won. That is one case, not a rate, but it is the right
shape of evidence: the ledger line as a second witness against the prose.

So the remaining work is NOT what I assumed:

3. **find a different oracle.** The honest candidate is the agents' own extracted misses: a
   round's `miss` calls should match the inline line for that round, and the two readings are
   independent (one from the prose body, one from a ledger line the extractor is told to use
   as a cross-check). That makes it the same shape as G3/G4 itself, so it has to be built as
   the gate rather than before it.
4. one of the three conflicts is instructive: ep107399's table records `B (both by Jessica)`
   and `K (all by Tiffany)` — the table's PLAYER field holds prose, not a name — while the
   inline reading finds nine duds against the table's three. Whether that is the inline parser
   over-capturing or the table summarising is exactly what step 3 has to settle.
5. then re-run G3/G4 and report coverage BESIDE pass rate, per era, and expect the recall
   figure to move. Treat a drop as the gate finally doing its job.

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
- [x] Extract board-state blocks (text form and the one-glyph-per-cell table form)
- [x] **Extract ANSWERS — 43,287 recovered (90.2%), 33,892 unique, NO LLM.** I had
      filed this as Phase 3 territory, wrongly. The recap prints a partially revealed
      board *and* writes the answer in the prose, so the board is a hard CONSTRAINT
      (same letter count, every revealed letter in position) and the right caps run is
      found by check, not guess. All 43,287 re-verify against their own board, zero
      failures. By type: 23,279 wheel, 11,190 rapid-fire, 5,059 bonus, 3,759 speed-up.
- [x] Fix board grouping: a blank line between board lines was ending the board
      (chopping `FRUIT CUP` into two puzzles), and a round legitimately holds SEVERAL
      puzzles (Triple Toss-Up three, Fortune Frenzy five) so boards are grouped by
      letter count instead of rejected as a length mismatch — 6,865 rounds rescued.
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
- [x] **Cross-check the two independent bonus sources** (`math/check.py bonus-sources`) —
      1,377 overlapping bonus rounds, **90.7% exact agreement on the pick**. This is
      external validation by two different transcribers, decades apart, and is far
      stronger evidence than either source's internal consistency.
- [x] Work the cross-check disagreements — **agreement now 92.8%** (was 90.7%),
      111 disagreements on 1,538 overlapping rounds. Added board ADJUDICATION: where
      the sources agree on the puzzle, the exact test *pick letters occurring in the
      answer == non-free letters revealed* decides which source is right. Verdicts:
      9 andynwof correct, 5 angelfire correct, 10 date-misaligned, 11 consecutive-date
      swaps, and **61 where both picks are consistent with the board**.
- [x] **EVIDENCE LIMIT reached on those 61.** Two picks that differ only in a letter
      that is NOT in the puzzle leave identical boards — a missed letter leaves no
      trace. Nothing in either text source can separate them; it would take the video.
      Recorded rather than resolved, and they are flagged, not dropped.
- [x] Recover rejected picks by disambiguating with the recovered ANSWER — the exact
      equality test breaks ties the board invariant alone cannot. **73% -> 81%**
      (4,695 -> 5,196 picks); ambiguous cases fell 843 -> 342.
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
- [x] Residual rows fixed — **validation problems now ZERO of 2,265** (was 172). A
      non-pick value in the LETTERS column means the row lost that cell, so the value
      is moved to PRIZE rather than validated as if it were a pick.
- [x] Residual tail drift fixed — the anchor is the WIN column, which only ever
      holds Yes or No, so a Yes/No sitting in PRIZE means the row is short by one.
      126 rows repaired; WIN is now Yes/No or empty in all but 5 rows.
- [x] **Established the free-RSTLNE date from the data: 1988-10-03.** Web sources gave
      only "1988". The data pins it: last six-letter pick 1988-09-30, first four-letter
      pick 1988-10-03 (the Season 6 premiere Monday). `parse_bonus.RSTLNE_FREE_FROM`
      now gates the rule by date, so pre-freebie picks are no longer flagged.
      Flagged rows: **172 originally, now 8** of 2,265.
- [x] Note: the data already captures **Wild Card extra letters** — a 5th letter
      trailing the pick (`H C D O   P`). Do not discard it as noise.

---

## Status (2026-09-22)

**Everything not blocked on a decision is done.** What remains needs D1, D2 or D3.

| Deliverable | State |
|---|---|
| Answer corpus | **43,287 answers**, 33,892 unique, split wheel / rapid-fire / bonus / speed-up. All board-verified. |
| Bonus picks | **5,196** from recaps + **2,055** from the recovered Angelfire set; **92.8% agreement** where they overlap. |
| Guess sequences | Structure + gate built and tested. Extraction itself is Phase 3 (**D3**). |

Known evidence limits, recorded rather than papered over:
- The penalty box exists in only 31% of recaps, so the gate's second check is capped there.
- 61 pick disagreements are unresolvable from text (a missed letter leaves no trace).
- 3,306 answers are not recoverable deterministically and 1,385 are ambiguous; those need the LLM pass.

---

---

## MISS BIAS — the gate does not catch it (measured 2026-09-22)

**The board-reconstruction gate validates that recorded HITS are complete. It does
NOT validate that MISSES are complete.** A called letter absent from the puzzle
leaves no mark on the board, so a puzzle whose misses were only partly written down
passes the gate looking perfect. Any strategy analysis over gate-passed puzzles would
therefore under-count misses, and under-count them *non-randomly* — recaps note a
miss when it was dramatic (a BANKRUPT, a blown solve) and skip routine ones.

So the corpus must be TIERED by how misses are recorded, not treated as one dataset.

| Tier | Source | Size | Why misses are trustworthy |
|---|---|---|---|
| **A** | Bonus rounds | 5,059 with answers (+2,055 independent from Angelfire) | **Complete by construction.** The pick is exactly 4 letters (3 consonants + 1 vowel); hits and misses follow from intersecting with the answer. A miss cannot hide, because the pick SIZE is fixed and known. |
| **B** | Speed-up rounds | **1,498 rounds / 10,557 ordered calls, 25% misses** | **Verified complete.** Strictly interleaved per player, and validated by: calls ∩ answer must EXACTLY equal the revealed board. 54% of speed-up rounds pass; the rest are rejected. |
| **C** | Main wheel rounds | 23,279 answers | **Miss data is NOT reliable.** Prose records hits richly (with wheel values) but misses only incidentally and inconsistently ("instant dud of T", "R for rats", "baffling K call"). |

### Why Tier C cannot currently be rescued by the penalty box
The penalty box would supply the missing miss ledger, but:
- it exists in only **31%** of recaps (100% S40-S43, 0% S26-S38), and
- its `Round N` rows do not map reliably onto the parsed rounds. Measured over 1,982
  episodes: positional mapping holds the "a dud is not in the answer" invariant only
  **61%** of the time; under best-fit assignment **803** penalty rows fit NO round's
  answer and **2,208** fit several.

### Consequence for the analysis
- Letter/word analysis over ANSWERS: unaffected, use all 43,287.
- Strategy analysis involving misses: use Tier A and B, which are unbiased.
- Tier C is usable for *what letters get called and in what order when they hit*, but
  a miss-rate computed from it would be biased low. Do not mix tiers without a tier
  column.

---

---

## PHASE 3 PILOT RESULTS (2026-09-22)

24 episodes, all carrying a penalty box so every gate applies. 7 subagents, with one
shard deliberately given to TWO agents.

| Gate | pilot 1 | pilot 2 | |
|---|---|---|---|
| G1 hits reproduce the board | 88% | **93%** | |
| G2 every turn transition explained | 89% | **98%** | the turn-structure gate |
| G3 misses match the penalty box | 26% | **69%** | miss completeness |

**Inter-agent agreement (alpha vs delta, 17 rounds, independent reads of the same
prose): 100% on call ORDER, hit set AND miss set** — 127 hits and 15 misses each,
identical. Small sample, but no divergence at all, including on the inferred misses
where two readers were most likely to differ.

### What the pilot was actually worth
Not the pass rates. Agents reading real prose found TWO pipeline bugs that no amount
of gate-tuning would have surfaced, because a merged round is perfectly
self-consistent while being wrong:

1. **Unmatched round labels** (fixed) — sponsor-prefixed Mystery rounds, Jackpot,
   Crossword, XL variants. 1,975 unmatched headers per 2,010 recaps sampled. Rounds
   +24%. This alone took G3 from 26% to ~69-77%.
2. **The Speed-Up round hides under "Round 4"** (fixed) — 1,360 rounds, 5% of all
   wheel-typed rounds. Play ROTATES after every call there, so the turn-accounting
   rule does not hold and G2 was failing correct extractions. Now retyped from
   content. speed_up 4,405 -> 5,763, which also grows Tier B.


### BLOCKER before scaling: a dollar figure does NOT imply a hit

The extraction prompt told agents "hits are normally announced with a value or
count". That is only true of ONE of the two notations, and the other is common.

| Notation | letters carrying it | miss rate | meaning |
|---|---|---|---|
| **leading**, `$900 T` | ~70,000 | **2.2-3.7%** | reliably a HIT |
| **trailing**, `T ($900)` | ~2,200 | **23.9-34.1%** | the wheel SPACE landed on; says nothing about hit or miss |

A pilot agent spotted this and attributed it to older 2000-era posts. Measured across
the corpus, that framing is wrong and would have under-applied the fix: the trailing
form appears in EVERY era (1,217 instances in 2015+, miss rate 23.9%) and carries the
same ~1-in-4 miss rate throughout. It is a NOTATION distinction, not a date one.

So the prompt must say: a LEADING dollar figure implies a hit; a TRAILING
parenthetical figure is the wheel space and implies nothing. Only membership in the
answer settles hit vs miss. Fix this BEFORE scaling -- re-running 6,400 episodes to
correct a prompt rule is the expensive mistake.

### Money semantics: `value` means two different things (reported, NOT yet verified)
A pilot agent reconciled stated round totals and concluded the leading form
`$1,200 R pair` is a GROUP TOTAL while the trailing form `R ($900)` is PER LETTER,
with vowels costing $250 in both eras. Its arithmetic checks were internally
consistent across several rounds, but I have NOT independently verified this over the
corpus. Treat `value` as "the figure the recap stated" and verify before any
money-based analysis.


### A THIRD value notation, to fold into the spec AFTER pilot 3 finishes

A pilot-3 agent hit a form the spec does not define — `9 S's for $6,850` — and had to
guess which of the two documented notations it belonged to. It guessed `leading`, and
measurement says that was right:

| notation | instances | miss rate | meaning |
|---|---|---|---|
| leading `$900 T` | ~70,000 | 2.2-3.7% | HIT; the wheel space landed on |
| **`T for $900`** | **12,325** | **2.0%** | HIT; money EARNED for that call |
| trailing `T ($900)` | ~2,200 | 23.9-34.1% | says NOTHING about hit or miss |

So the undocumented form is SIX TIMES more common than the one I did document. It
behaves like `leading` for hit/miss, but it means something different -- money earned
rather than the space landed on -- so it deserves its own `value_form: "earned"`
rather than being folded into `leading`. That distinction only matters for money
analysis, which is exactly the analysis the value field exists to support.

Also: `solves for $N` appears 2,182 times and is a ROUND TOTAL, not a call value.
It must stay `null` on the solve call, which is what the spec already implies but
does not say outright.

**Deliberately NOT applied mid-pilot.** Editing the spec while agents are reading it
would mean different agents working to different rules, which destroys the pilot-2 vs
pilot-3 comparison the run exists to produce. Apply after pilot 3 is scored.

### Open, surfaced by agents, not yet fixed
- [ ] **Crossword rounds have no single answer string**, so `known_answer` is null and
      the membership self-checks cannot run. Two agents independently hit the same
      episode and both correctly refused rather than guess. The prose is fully
      readable; it needs an answer SET per crossword round, or a relaxed check.
- [ ] **A "PUZZLER" bonus puzzle shares a round's prose** with the main puzzle
      (ep 112587: calls belong to THE FAR EAST, `known_answer` is PAGODAS). Same
      class as the merged-round bug, different cause.
- [ ] Several rounds have `known_answer: null` but a puzzle recoverable from the
      prose or the carried-over board. Worth a second answer-extraction pass.
- [ ] **Recap counts are sometimes wrong** ("seven E's" where the answer has six;
      "$1,600 R pair" where the answer has four R's). The ANSWER gives the true count
      deterministically, so counts should be recomputed rather than trusted.
- [ ] Fix the prompt's value rule (see BLOCKER above) before any scaled run
- [ ] Settle two schema conventions the agents split on, then re-state them in the
      prompt: whether Express-round vowels are `buy_vowel_hit` or `hit`, and whether
      speed-up `value` is the stated per-consonant amount times count, or null.

### Operational notes for scaling
- 3 episodes per agent works; 7-8 hit the 600s watchdog and stalled.
- Write each episode immediately. Three agents died mid-run in pilot 2 and every
  finished file survived, because nothing was batched to the end.
- One failure wave was a transient TLS error, NOT a local misconfiguration: checked
  and `NODE_EXTRA_CA_CERTS` is unset, no proxy is configured, and a direct HTTPS call
  to the API verifies cleanly. Retry rather than reconfigure.

---

## PILOT 3 (2026-09-22) — same 24 episodes as pilot 2, so directly comparable

| Gate | pilot 2 | pilot 3 |
|---|---|---|
| G1 hits reproduce the board | 91% | 90% |
| G2 every turn transition explained | 97% | **100%** |
| G3 misses match the penalty box | 61% | **81%** |

Inter-agent agreement, 17 rounds read independently by two agents: **100% on the hit
set AND the miss set**, 94% on exact call order (one round differs in ordering only).
127 hits and 15 misses each, identical.

### My metric was wrong, and it hid the result
G3 first read **48%**, which looked like a regression. It was not. The spec made
agents properly conservative, so they now mark a round `unclear` instead of guessing
— and an abstained round contributes NO misses, so the episode's miss set is short BY
DESIGN and G3 failed it. Split by abstention: **81% where the agent extracted
everything, 27% where it abstained.** The gate was scoring a careful extractor as
worse than a reckless one. Now reported as two separate populations.

### Two more fixes the agents surfaced
- `repeat` is now a TERMINATING outcome. A repeat forfeits the turn in the real game,
  so a run legitimately ends on one. An agent predicted this would trip the validator
  before it did; it accounted for the last G2 failures, and G2 is now 100%.
- **Bare `Express Round` was unmatched** by the splitter (only `PP/Express Round` and
  `XL PP/Express Round` were), so an Express round merged into its predecessor. Same
  class of bug as the sponsor-prefixed Mystery rounds. Fixed.

### Proposed rule, evidenced but NOT yet implemented: SPEED-UP puzzle carry-over
When a final wheel round times out, its puzzle carries into the Speed-Up, so that
round has `known_answer: null` and an empty board while the Speed-Up's OPENING board
is pre-filled with exactly the letters the timed-out round hit. An agent found two
clean cases and, importantly, one clean NEGATIVE case where the test correctly does
not fire — so it discriminates rather than rationalises:

- ep 133562 R4 `$500 T, $500 L` -> Speed-Up opens `________L _T____`, T=1 L=1 in
  REHEARSAL STUDIO, M absent. Reconciles.
- ep 112587 R4 `S pair, T trio, three I's, H` -> Speed-Up opens
  `IT ___ __I_S ____ T_ THIS`, all four counts exact.
- ep 160701 R4 -> Speed-Up opens with NOTHING pre-filled and counts contradict. Does
  not fire, correctly.

Rule: when a timed-out round's calls exactly account for the letters pre-filled on
the following Speed-Up's opening board, the puzzle carried over and that answer
applies to both. Verify corpus-wide before adopting; it would recover rounds that are
currently unusable for want of an answer.


### REJECTED (for now): "the previous round's solver spins first" as a fourth gate

An agent proposed this as a cheap corpus-wide check for a MISSING OPENING TURN --
and a missing turn takes a miss with it, so it would have been valuable. Tested
before adopting, over 4,956 round transitions:

**It holds 34% of the time.** That is essentially chance for three players, and it is
flat at 28-38% across every season from S12 to S43.

A uniform one-in-three usually means the TEST is broken rather than the rule. There
is an obvious confound: from S18 the toss-up winner starts the following round, so
the previous wheel round's solver is not who spins first. But the rate is the same in
the pre-toss-up seasons, where the rule should hold, so the confound does not explain
it and something in the measurement is probably also wrong.

NOT adopted either way. A gate that fires on two thirds of all rounds would flood the
real signal, and adopting an unverified invariant is how a wrong assumption gets
baked in. Revisit only with a corrected test; do not implement on the strength of the
original argument, which was plausible and still did not survive contact with the
data.


## CALIBRATION RESULT (2026-09-22) — the miss question, answered

**Miss recall is 100%: all 281 penalty-box misses were recovered, across 59 episodes
pooled over three runs.** Precision is 82% (342 misses recorded, 281 confirmed).

That is the direct answer to the selection-bias worry that started Tier C. We are not
LOSING misses. If anything we record more than the penalty box does, and over-reporting
is the far less dangerous direction for strategy analysis than under-reporting.

**The 63 extras are NOT explained.** The obvious hypothesis -- that they are bought
vowels, which miss but are not "duds" and so never appear in the penalty box -- was
tested and FAILED: the extras are 11% vowels against 12% for the confirmed ones, i.e.
no enrichment at all. They are either misses the penalty box omits for some other
reason, or extraction false positives. Open.

### G3 was a misleading metric
Episode-level exact match is all-or-nothing over ~5.6 misses per episode, so ~90%
per-miss accuracy reads as ~55% per-episode. G3's movement between runs (78%, 64%,
60%) was mostly that harshness plus sample composition, not quality drift. **Report
per-miss recall and precision, not G3.**

### Gate behaviour is era-dependent for G1 only
Pooled over all three runs:

| | G1 | G2 | G3 (episode-level) |
|---|---|---|---|
| S25 and older | 80% | 100% | 51% |
| S26 and newer | 93% | 100% | 55% |

So G1 varies by era -- older recaps are genuinely harder -- while G2 holds at 100%
everywhere and G3 is flat, confirming it is the metric rather than the era.

### A/B on the SAME 30 episodes, before and after the export fixes
`math/check.py run-diff`, holding episodes fixed so a gate change cannot be confounded by a
different draw:

- unclear rounds **13 to 5**
- **8 rounds recovered, 0 regressed**
- **+63 calls**

Gate percentages did NOT rise, and that is expected rather than disappointing: the
recovered rounds are the hard ones, and they moved from being excluded to being in the
denominator. Recall improved at constant precision.

One recovered round was checked adversarially because the earlier run had called it
"genuinely unrecoverable": ep 139494 Round 4. Its hits are all in the carried answer
and the letters the earlier agent thought were hits are recorded as misses. The
recovery is sound and the earlier verdict was the mistake.

### Throughput, measured
30 episodes across 6 agents at 5 each, 30 of 30 complete, no stalls. About 225
episodes/hour at 6-way parallelism, so the full 6,394 is roughly 28 hours, halving
with double the parallelism.



## TRIAL 2 (2026-09-22) — the board-coverage check, A/B'd on the SAME 30 episodes

Seed 77, same 30 episodes as the previous batch, so the only variable is RULE 5's new
board-coverage self-check. Both runs stamped with the same `build_calls.py`.

| | before | after |
|---|---|---|
| verified_exact | 129 (97.0%) | 129 (97.0%) |
| verified_gapped | 2 | 3 |
| contradicted | **2** | **1** |

**The headline did not move, and that is the honest result** — but the composition did,
and in the direction that matters. Both runs surfaced exactly the same two G1 problems.
The check did not find new defects; it correctly DIAGNOSED one that previously shipped
as a contradiction:

- **103186 PP/Express** — `contradicted` before, `gapped` after. `R` is revealed in
  `BETTER` and no call in the prose explains it. The recap genuinely omits the call, so
  the round is a gap, not an error. The agent caught this itself and placed the marker.
- **156856 Mystery** — identical in both runs, and NOT an extraction error at all. See
  the source-board section below.

### The remaining 3% decomposes, and only half of it is reachable

Of the 4 non-exact rounds:

| round | cause | reachable? |
|---|---|---|
| 156856 Mystery | source board contradicts itself | yes — `prose_answer` + the new G1 guard |
| 137336 Round 4 | recapper hedged a possible cut; nothing demonstrably missing | judgement, see below |
| 103186 PP/Express | recap omits an `R` call outright | **no** |
| 143667 Speed-Up | recap omits an `N` call outright | **no** |

So roughly **1.5% is a hard floor set by the source** — two rounds where the recapper
simply did not write the call down. No amount of spec or gate work recovers those; the
only fix is a second source. That is the real answer to "how much of the 6% can go."

### A self-contradicting board cannot convict anyone (fixed)

156856's Mystery Round printed `SUN-DRENCHED BEACHES` as
`S _ N - D R _ E N C H _ D` / `_ _ A C H _ S`. `DRENCHED` is eight letters and the
board has nine cells; the spurious `E` is lit there while both of `BEACHES`' E's are
blank. The physical board reveals every occurrence of a letter at once, so this board
is impossible and the extraction against it was correct.

`validate_extraction.board_inconsistent()` now tests a board on its own terms — cell
count against the answer's letter count, and uniform reveal per letter — and G1 reports
`n/a SOURCE BOARD INCONSISTENT` with the reason instead of `DROPPED CALL`. It needs an
answer to align against, which that round lacked because the agent left the
prose-stated answer in a note, so **the spec now requires `prose_answer`**. Board-only
comparison is the weakest form of G1 and cannot tell a dropped call from a mistyped
board.

### The new check's own failure mode, and why it did not fire

A coverage check can be satisfied by CHANGING a letter rather than by finding the
missed one. Five calls carry `inferred: ["letter"]` in this batch and all five share
one signature: the prose names a letter that was **already called** — a repeat, which
ends the turn — while the player visibly keeps going, and the board reveals exactly one
unaccounted letter of matching occurrence count.

| episode | prose | recorded | contradiction in the prose |
|---|---|---|---|
| 136720 | `$1,200 N pair` | S | N already called by David |
| 167255 | `$700 P` | B | P just called by Desmond |
| 157786 | `$1K T pair` | P | T already called by Terri |
| 169418 | `$7K T pair` | S | T absent from the answer, just called as a dud |
| 137201 | "the remaining P" | P | letter not written out at all |

The turn-structure rule is doing the work here, not the board — which is what makes
these credible rather than convenient. Three also reconcile against the recap's stated
solve total. Two recorded only the board in the `note`, though the agent's report shows
it had checked the money; the spec now requires the board-INDEPENDENT corroboration on
the call, since a note saying only "the board reveals X" is equally true of an invented
letter. `python3 math/check.py inferred-calls` pulls every inferred call out for review.

### Open question for the user: does a hedged cut make a round `gapped`?

137336 Round 4 was marked `gapped` on the strength of the recapper's parenthetical
"there may have been a cut", with complete board coverage, clean turn accounting and
exact money reconciliation. The agent itself argued it should be `exact`.

**Recommendation: leave it `gapped`.** A dropped stretch of pure MISSES is invisible to
board coverage (nothing revealed) and to money (a miss earns nothing) — so "nothing is
demonstrably missing" is weak evidence precisely when misses are the quantity being
measured, which they are here. G2 catches a miss dropped at a run boundary and G5 may
catch a whole run vanishing, but neither is complete. Conservative is right for Tier C.


## THE 156856 CONTRADICTION, FIXED (2026-09-22) — and what it led to

`contradicted` is now **0** on the trial batch and `usable incl. gapped` is **100.0%**.

| | before | after |
|---|---|---|
| verified_exact | 129 (97.0%) | 129 (97.0%) |
| unverified_exact | 0 | 1 |
| verified_gapped | 2 | 3 |
| contradicted | 2 | **0** |

The round is `unverified_exact`, which is the honest stamp: the calls are exact and
nothing contradicts them, but the recap's own board cannot confirm them because the
board is broken. Re-extracted under the updated spec so it carries `prose_answer`,
which is what lets G1 align the board against the answer and name the source defect
instead of charging a dropped call to the agent.

### One defect, two symptoms

The extra cell did not just break G1 — it broke ANSWER EXTRACTION first, and that is
why the round reached the agents undefended:

    board cells 19   vs   SUN-DRENCHED BEACHES letters 18
    board_matches(...) -> False          (corrected board -> True)

`board_matches` requires equal length, which is right — it is the constraint that
turns "find the answer in the prose" from a guess into a check. But a recapper who
types one cell too many destroys the match, the puzzle is reported as having no answer
at all, and that report looks identical to a puzzle whose answer was never written
down. `known_answers: []` then forced G1 into its weakest, board-only form.

### The off-by-one class: 253 puzzles, at least three different causes

`python3 math/check.py board-typos` measures it (and adopts nothing — a near-match is not
evidence enough to record an answer). 253 puzzles, 0.49% of those with a board, have
exactly one prose candidate that matches except for a single cell. Inspecting them,
they are NOT one bug:

- a genuine extra cell typed into a word (`P__RTICIPAT___` for `PARTICIPATING`)
- **the prose weaving a lowercase parenthetical into the answer** — `I (may) NEED MORE
  BANDWIDTH`, `I (already) FOUND A NEW JOB`. Both caps-run patterns need four
  characters, so a standalone `I` was never captured as a run and the existing
  rejoin-across-a-parenthetical machinery had nothing to join to. **FIXED**, anchored
  on a candidate the prose actually shows the word before: 48,061 to 48,074 answers.
- the prose MISSPELLING the answer (`ENGAGMENT` for `ENGAGEMENT`) — not fixable here.

### A wrong-answer class this turned up, worth auditing

The two bonus answers the fix removed from `answers.csv` were both WRONG:

| board | old answer | what the prose actually says |
|---|---|---|
| `_ TR_P__` | `A TRIPLE` | "She **struck out w/** A TRIPLE" — the answer fits `A TROPHY` |
| `A P___LE` | `A PUDDLE` | "**It's not** A PUDDLE, POODLE, PEBBLE, or PICKLE...but they solved A (literal) PUZZLE" |

Both are now `ambiguous` rather than confidently wrong, which is the right outcome —
but the mechanism generalises and nothing currently catches it: **a contestant's FAILED
GUESS is printed in caps, and on a short, heavily-blanked bonus board it can uniquely
fit.** The board gate cannot help, because a wrong guess of the right shape passes it.
Bonus is already the weakest type (81% recovered, 1,036 ambiguous). There IS an
independent oracle available — `bonus_crosscheck.json`, 92.8% agreement with the
Angelfire source over 1,538 overlapping rounds — so the size of this class is
measurable rather than a matter of opinion. NOT yet done.


## BONUS-ANSWER AUDIT (2026-09-22) — the second source, used as an oracle

`python3 math/check.py bonus-answers`. 1,631 bonus rounds overlap the Angelfire compendium,
transcribed by a different person from a different viewing. **They agree 98.3%** (now
98.5% after the fixes below). 27 disagreements, every one read by hand.

**Angelfire is NOT an authority — it is a second opinion that says where to look.**
Both sources are wrong in some disagreements: `HALBIUT` for HALIBUT is their typo, the
whole 1992 block is their date misalignment, and one row carries `Yes` from the win
column. So the audit FLAGS and REPORTS; it never overwrites.

### Fixed: a board that reveals NOTHING is not a check

Matching a prose candidate to a board is a check rather than a guess only because the
revealed letters pin it down. With nothing revealed it constrains LENGTH alone — no
constraint at all on a three-cell bonus puzzle. Two answers rested on one, and both
were garbage: **`K UK`** and **`W-EE-.`** were sitting in `answers.csv` as bonus
answers. Disagreement rate by reveal strength:

| revealed cells | compared | disagree | rate |
|---|---|---|---|
| 0 | 2 | 2 | **100%** |
| 1 | 17 | 1 | 5.9% |
| 2 | 96 | 2 | 2.1% |
| 3 | 221 | 6 | 2.7% |
| 4 | 300 | 4 | 1.3% |
| 5+ | 995 | 12 | 1.2% |

`extract_answers.REVEAL_MIN = 1` now refuses a prose match against a zero-reveal board.

### Fixed: seven answers an independent source contradicts are no longer asserted

Where Angelfire's puzzle ALSO fits our board, the evidence does not choose between
them, which is the same condition `extract_answers` already treats as ambiguous —
just with the candidate coming from outside. Those rows now carry
`flag = disputed_second_source`. **Consumers of bonus answers should exclude or
inspect them.**

| date | ours | angelfire | prose says |
|---|---|---|---|
| 2002-11-29 | BEER MUG | BEAR HUG | "BEER MUG was close but not good enough" — **theirs** |
| 2004-11-15 | ROBIN BALBOA | ROCKY BALBOA | "Warren blew it w/ ROBIN BALBOA" — **theirs** |
| 2004-02-10 | MOVIE SAMEDAY | MAYBE SOMEDAY | "off target w/ MOUSE, and MOVIE SAMEDAY" — **theirs** |
| 2006-10-30 | GET LUCKY | HOW LUCKY | "got as close w/ GET LUCKY. HOW (un)LUCKY" — **theirs** |
| 2002-11-26 | CUP OF FLOUR | BAG OF FLOUR | "He got a CUP OF FLOUR and won" — **ours** |
| 1992-12-09 | HALIBUT | HALBIUT | their typo — **ours** |
| 2013-03-04 | VACCUMING | VACUUMING | a spelling, not a different answer |

### REJECTED, with numbers, so it is not re-chased

Andy has a consistent failed-guess vocabulary ("blew it w/", "off target w/", "was
close but not good enough"), and rejecting any answer appearing near one LOOKS like
the systematic fix. Measured: **4 true positives against 79 false rejections.** His
wordplay habitually weaves the REAL answer into exactly such a sentence — "She WIPED
OUT with CMPA and didn't have the FLEXIBILITY" is the answer FLEXIBILITY, and the
marker describes the letters she picked. Discarding 79 correct answers to catch 4
wrong ones is a bad trade. Not implemented.

### Still open on bonus answers

- The residual wrong-answer rate on bonus is roughly **4 in 1,631 (0.25%)** that the
  second source can see. Outside the overlap (3,400 bonus answers with no second
  source) nothing measures it, and that is a real limit, not a solved problem.
- Bonus stays the weakest type: 81% recovered, 1,035 ambiguous.
- `angelfire_off_board` 12 and `date_misalignment` 6 are defects on THEIR side; they
  do not affect our corpus but they cap how much oracle is usable.


## A NULL CYCLE IS INVISIBLE TO BOTH GATES, BY CONSTRUCTION (2026-09-23)

Measured while running the complication batch, and it changes what `gapped` means on
654 rounds.

A "null cycle" is a rotation in which nobody put a letter on the board. Two properties
follow, and together they defeat every structural check we have:

1. **Board coverage cannot see it.** A scoreless cycle is all MISSES, and a miss
   reveals nothing. Coverage closes identically whether the cycle's calls are recorded
   or not. Verified on every null-cycle round in the batch: coverage passed in all of
   them, gapped and exact alike.
2. **Turn accounting cannot see it either.** A null cycle is ONE FULL ROTATION, so
   dropping it returns play to the very player who would have been next anyway. The
   players either side of the hole stay ADJACENT in the cycle. Measured on the 8
   gapped null-cycle rounds: 4 show perfect adjacency, 3 have the gap at the round's
   head (nothing before it), and only ONE (57342, Debbie to Debbie) shows a skip —
   and that one is a PARTIAL cut, not a whole cycle.

So the turn-structure rule — which is what makes miss-completeness checkable
corpus-wide on ordinary rounds — has exactly one blind spot, and a null cycle sits
squarely in it. **The recapper's own annotation is the only evidence the cycle
happened.** That makes `gapped` the correct conservative marking and makes the misses
inside a null cycle UNRECOVERABLE. Since misses are the point of Tier C, this is a
real bound, not a formality.

### But the PHRASE is ambiguous, and two agents caught it independently

`NULL CYCLE` does not always mean "unrecorded". In the 1990s retro recaps it often
annotates a cycle whose calls ARE all listed:

    "we then had a null cycle: his K call, Diane's V call, and Lesley's D call"   (50522)
    "We had an instant null cycle: Dennis's T call, Jenny's S call on the Free
     SPIN, and Doreen's L call."                                                 (52017)

In both the episode's own DUDS ledger lists exactly those calls and no more, so
inserting a hole would have INVENTED one. Both agents marked the round `exact` and
flagged the reasoning; the batch split 8 `gapped` / 2 `exact` on judgement rather than
on the string.

How often the marker sits inside a listed play-by-play, measured phrasing-agnostically
(a `Name:` call token on both sides of it), rises sharply with era:

| era | null-cycle rounds | marker inside a listed play-by-play |
|---|---|---|
| S10-S20 | 164 | 30% |
| S21-S32 | 222 | 51% |
| S33-S44 | 268 | **72%** |
| all | 654 | 54% |

(An earlier count of 4% was WRONG: it matched one era's phrasing, `"his K call"`, and
missed the modern inline form `"Tom: R (DUD; NULL CYCLE)"` entirely. Recorded here
because it is exactly the "a measurement is only evidence of what it measured" trap.)

**Consequence for the spec:** `NULL CYCLE` must NOT be an automatic gap trigger. The
test is whether the cycle's calls are listed, and the agents can tell. Leave the
judgement with them, and keep the annotation itself as the reason for the gap when
they are not.


## THE COMPLICATION BATCH (2026-09-23) — the other 30% of the corpus, measured at last

30 episodes carrying a null cycle, crossword, torn round or Puzzler, exported with the
new `--complicated` flag. **140 rounds, against the regular batch's 133.** Every Tier C
figure before this described only the easy 69.8%.

| | regular | complicated | corpus-weighted |
|---|---|---|---|
| verified_exact | 97.0% | **82.1%** | **92.5%** |
| unverified_exact | 0.8% | 7.9% | |
| exact ordering | 97.7% | **90.0%** | **95.4%** |
| verified_gapped | 2.3% | 7.1% | |
| contradicted | 0.0% | 0.7% | |
| abandoned | 0.0% | 2.1% | |
| usable incl. gapped | 100.0% | **97.1%** | **99.1%** |

Complicated episodes are meaningfully harder — but not by the margin the raw first run
suggested, because the GATES were wrong about them before they were.

### The gates were mis-measuring the very thing the batch existed to test

**A torn round's two halves are ONE puzzle, and G1 did not know.** When the final spin
comes mid-round, the puzzle is played first on the wheel and then under Speed-Up rules,
and the recap prints the Speed-Up's board already showing everything the fragment
revealed. G1 checked that board against only the Speed-Up's own calls, so every one of
the fragment's hits read as a dropped call.

Not a rare edge: **9 of the 10 G1 failures were this**, and in all 9 the "unexplained"
letters were EXACTLY the fragment's hit set — set equality, not a superset. Four agents
had already noted they were satisfying coverage "across the tear". Fixed via
`walk_rounds()`, which holds the seam rule in ONE place because `build_calls` needs it
too — it reused `validate_round` but passed no carry, so it went on reporting the old
number after the validator was fixed.

**Contradicted: 10 to 1.** The survivor (63925 Round 1) is a board the recapper
mistyped, argued through by the agent on money grounds.

**G6 now skips crosswords.** A crossword is a grid of INTERLOCKING words that SHARE
cells, so a letter's board-cell count is not its count across the word set — GUM and
MAIL share one M. Three correct extractions failed on that arithmetic. The board, which
G1 already uses, is the right check.

### What is genuinely harder about these episodes

- **Gaps are 3x more common** (7.1% vs 2.3%), almost all of them null cycles — and per
  the section above those are irrecoverable by construction.
- **`unverified_exact` is 10x more common** (7.9% vs 0.8%): rounds that are correct and
  self-consistent but have no board to confirm them.
- **3 rounds abandoned**, all the same shape: a CROSSWORD with `known_answers` empty
  AND `board_states` empty, because that recapper printed no grid. Every one had
  complete, self-reconciling prose; two agents put the full sequence in a note rather
  than lose it. **A word-set field would recover all three** — see below.

### Pipeline defects the agents surfaced (NOT extraction errors, NOT yet fixed)

1. **A truncated answer in a task file.** 50522 R1 carries `HARRIET` where the puzzle is
   the FILL IN THE BLANK `HARRIET ? STOWE`. The S, O and W hits live in STOWE, so a
   membership check falsely convicts three correct hits — this is the whole of the
   remaining G6 failure. Worth measuring how many FILL IN THE BLANK answers lost their
   `?` cell.
2. **A non-board parsed as a board state.** 50522 `board_states[2]` is
   `"____-L__E_ D_________S"`, the RED LETTER display, not a reveal state.
3. **Crossword word-sets have nowhere to live.** `known_answers` holds strings; a
   crossword needs a SET. Costs 3 rounds outright and forces `prose_answer` abuse in
   several more.
4. **A contradictory answer.** 63925 R4's recap prints `WILL SMITH AS HUTCH` both for a
   solve it calls "painfully off by a letter" and for the correct one; the board fits
   HUTCH and HITCH equally. No call depends on it, but the upstream answer is suspect.
5. **"PP/Express Round" is used as a LABEL, not a signal.** Four rounds carry it with no
   Express landing or run anywhere in the prose. Anything keying Express behaviour off
   the label will be wrong.


## PRE-RUN FIXES (2026-09-23) — all five defects, and the corpus re-exported

The user asked for every fix before the full run. Four of the five are fixed; the
fifth is a single unresolvable source contradiction.

### 1. A board truncated at a single-cell line — FIXED
FILL IN THE BLANK prints its blank word as a lone `?` between spaced-out lines, and
`looks_like_board_line` rejected it (too short, too few tokens), truncating the board
there. `H A R R I E T / ? / S T O W E` came through as `HARRIET`, so the S, O and W
hits read as calls on letters not in the answer — the whole of the remaining G6
failure. A lone cell may also OPEN a board (lookahead for a real board line), which
recovered `A BIRDHOUSE` and `A PHOTOGRAPHIC MEMORY`.

**Only `?` and `_`, never a letter.** The first attempt accepted any single-cell line
and cost **66 answers** by merging boards that were correctly separate — a strictly
worse trade, caught only by measuring. Final net is −14 answers and quality UP: what
left was crossword GRIDS flattened into fake answers (`CANDLESTICK AL BREADM`,
`LIBERTY UU CGAGA`, `DOZER ON FROG`) and individual crossword WORDS recorded as a
round's answer.

### 2. A RED LETTER display read as a board — FIXED
The board-only branch took `boards[-1]`, and a round's last board is not always a
reveal state: 50522's Speed-Up ends with `____-L__E_ D_________S`, the RED LETTER
bonus display, which HIDES cells the real final board shows. Now takes the
most-revealed board, the rule `pick_board` already used.

*A general monotonicity detector was tried and ABANDONED* — reveals are monotonic
within a puzzle, but the test flags 444 puzzles, overwhelmingly Triple Toss-Ups and
Fortune Frenzies whose SEVERAL DISTINCT puzzles share a letter count and are grouped
together. It does not separate the classes. Recorded so it is not re-chased.

### 3. Crossword word sets — FIXED (schema + gate)
Bigger than the 3 abandoned rounds suggested: **266 of 673 crossword rounds print no
grid at all**, leaving neither an answer nor a board and nothing to gate against.
`crossword_words` now carries the set when the prose names it, and G1 checks
MEMBERSHIP against the union — every hit in some word, no miss in any. **Counts are
deliberately not checked**: the words interlock and share cells, so `GUM` and `MAIL`
share one `M` and the board shows a pair where the list holds three.

*Automatic extraction of the word set from prose was tried and REJECTED.* Two sampled
recaps state it outright (`She solves DIPLOMA, GOWN, CAP, PARTY for $2,550`), but
across the population most solve sentences say only "solve". The first two samples
were unrepresentative; the agent records the set when stated and marks `unclear` when
not.

### 4. "PP/Express Round" as a rule signal — CONFIRMED HARMLESS, documented
The only use of the label anywhere is round TYPING (`recap_parse` maps it to `wheel`);
nothing keys Express pricing off it. Four rounds in one batch carried the label with no
Express play at all. The spec now states that a round LABEL is never a rule signal.

### 5. A recap that contradicts itself on an answer — NOT FIXABLE
63925 R4 prints `WILL SMITH AS HUTCH` both for a solve it calls "painfully off by a
letter" and for the correct one; the board fits HUTCH and HITCH equally. No call
depends on it. Recorded, no mechanical resolution.

### `landed_on` is now the SPACE (user's decision, 2026-09-23)

"Landed_on should have the number that was landed on." The conversion depends on
`value_form` — which is the entire reason that field is recorded:

| notation | example | means |
|---|---|---|
| `leading` | `$1,100 T pair` | TOTAL for the call |
| `earned` | `T for $900` | TOTAL for the call |
| `trailing` | `3 S's ($600)` | PER LETTER — already the space |

`build_calls.spin_info` copied `value` straight in regardless, which hit **28% of
spins**:

| | mean "space" | max | spins over $5,000 |
|---|---|---|---|
| before | $1,250 | **$14,000** | 12 |
| after | **$789** | $10,000 | 2, both real |

A $14,000 wheel space exists on no wheel. Worse, the error scaled with how many letters
a call revealed, so it skewed NON-uniformly — good calls looked like they landed on
bigger money, which is exactly backwards for strategy analysis.

**Corroboration for dividing**, against spins the recaps state DIRECTLY in trailing
notation (no division involved): every derived value is a multiple of 50, and 97.1% are
values that independently occur as a stated space; the two vocabularies match.

**A total that does not divide by its own letter count gives `UNKNOWN`**, never a
fractional space — 3 of ~483 derived calls, and **2 of the 3 are self-identified SAME
LETTER bonus calls**, where the total carries bonus money on top of letter money. So
the divisibility test doubles as a detector for a contaminated total.

### Corpus re-exported
`math/data/local/extraction/full/tasks` — **6,377 episodes, 48,492 rounds, 24 shards**,
syndicated only per D2. 7.5% of rounds carry no answer; 571 carry a `carried_answer`.
Verified the fixes reached the task files (`50522 Round 1 -> ['HARRIET ? STOWE']`).
Ready for the full run pending D3.


## HOW THE SPEC'S RULES WERE SETTLED (moved out of EXTRACTION_SPEC, 2026-09-25)

A prompt audit found the spec carrying ~12 lines describing what PREVIOUS AGENTS did —
"four agents confirmed", "tagged it that way 22 times out of 23", "split 12-to-3 before
the rule was written". That is provenance for a human reader, and it prescribes nothing
to the agent reading it, while costing roughly 244 tokens on every one of 6,377
episodes. It lives here instead; the rules and every CORPUS measurement stayed in the
spec, because those are the method an agent applies to a new ambiguous case.

- **`inferred` as a list, not a bare string** — agents split on this in early testing
  and a mixed-type field is unparseable.
- **`count` is the answer's true count** — two agents resolved a prose/answer mismatch
  in opposite directions, which is why the spec now states the direction outright.
- **What counts as `inferred`** — two testing agents read an earlier wording as "a bare
  or trailing-only call is inferred" and flagged 41% and 43% of all calls, which is
  what makes an over-broad reading of that field useless.
- **Count-first values (`three $5K C's`) are PER LETTER** — agents tagged the form as a
  total 22 times out of 23 before the rule existed; two reached the per-letter answer
  independently by reconciling against stated round totals, and the wheel-value test
  then settled it 23-to-1. A worked example (a Mystery Round summing to exactly $6,650
  per-letter against $2,650 as totals) was also cut from the spec: the four-row table
  above it pins the format completely.
- **A failed vowel buy still costs $250** — two agents confirmed independently; their
  rounds close to the dollar only with the failed buy charged.
- **Free Play vowels are free** — four agents split 12-to-3 before the rule was written,
  which is the kind of disagreement that corrupts the money columns silently.
- **One-peg wedges flanked by BANKRUPTs** — three calibration agents confirmed the
  $10,000 case arithmetically against the recaps' own BANKRUPT TRASH totals.
- **`solve` is required on every round** — pilot agents split on whether to emit it,
  which made the field unusable.

The same audit turned one unenforced spec rule into a check: RULE 5 asks for
corroboration INDEPENDENT of the board when a corrected letter is recorded, and nothing
verified it. `math/check.py inferred-calls` now flags a board-only justification. Run over all four
batches it found exactly one (trial, ep 167255) and no false positives — the agent had
checked the money and simply did not write it into the note.

## Open decisions (mine to raise, the user's to make)

- **D1 — Compendium access. ROUTE CHOSEN 2026-09-23: the user signs in to the Google
  Sites mirror themselves.** The agent cannot and must not attempt the sign-in.
  What is needed back is a CSV / Sheets export of the puzzle table, or a share link
  that needs no auth, dropped anywhere in the repo; it then gets wired in as a second
  source exactly as the Angelfire compendium is. **Why it matters:** ~3,400 bonus
  answers currently have NO second source at all — the 98.3% cross-source agreement
  covers only the 1,631 rounds that overlap Angelfire.
- **D2 — scope. DECIDED 2026-09-23: SYNDICATED ONLY.** The other post kinds stay
  parsed and counted but out of scope for extraction: daytime 1,012, celebrity 150,
  UK 94, Aussie 61, Wheel 2000 17. Noted for a possible later pass — they are
  different formats and rule sets, so they would need tagging and segmenting before
  they could join a strategy analysis rather than contaminate it.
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

## RESUME: how a killed full run continues (built and tested 2026-09-28)

The full pass is ~240M tokens over 28–50 hours across 24 shards. Until today **no resume
existed**, and the obvious recovery — re-running the export — is the single worst move
available, because it rewrites every task file. `snapshot_run` verifies each task against
the sha recorded at export time and refuses a run whose input has drifted, so a re-export
strands **every episode already paid for**, not just the unfinished ones.

**Demonstrated, not assumed.** Re-exporting `rand1` today with its own recorded settings
(`--n 30 --seed 7 --standard-only --min-season 34 --overlap 4`) picks the identical 30
episodes and still produces byte-DIFFERENT task files, because `format` and `stake` were
added to the task shape this morning. That is the failure in miniature.

**So resume re-shards the tasks already on disk and never regenerates them:**

    python3 math/snapshot_run.py --run math/data/local/extraction/full --pending
    python3 math/snapshot_run.py --run math/data/local/extraction/full --pending --pending-shards 24

The first reports `done` / `pending`. The second writes `pending_shard_1..24.txt` into
`tasks/`, covering only the episodes still missing a result; point the agents at those
lists instead of `shard_N.txt` and the run continues. A run whose tasks have drifted
**refuses to emit a resume list at all** rather than handing back one that would produce
unjoinable output.

Verified end to end on a copy of `rand1`: 30 tasks, 7 result files deleted, `--pending`
named exactly the 3 episodes left with no result at all, the shard lists covered exactly
those 3, and `diff -r` confirmed no task file was rewritten. `test_snapshot_run.py` pins
all four behaviours on synthetic fixtures.

**KNOWN LIMITATION — resume restores PRIMARY coverage, not OVERLAP coverage.** An episode
counts as done if *any* agent filed a result, which is correct for the primary pass but
means a killed second reading of an overlap episode is not detected. In the test, deleting
foxtrot's 4 overlap results left those episodes looking complete because echo had already
read them. The overlap set is named in `tasks/shard_overlap.txt`, so it is recoverable by
hand — diff that list against the results that carry the second agent's name — but it is
not automatic. Worth fixing only if the overlap measurement matters after a crash.

## MERGED ROUNDS: a swallowed round leaves no trace in any counter (measured 2026-09-28)

An extraction agent found ep 66113's `$2K Tossup` carrying the **whole of Round 1** — a
Crossword round, 17 calls, its own grid and its own answer — inside a round typed `toss_up`.
`EXTRACTION_SPEC.md` tells agents to skip `toss_up`, so following it literally drops a
complete, self-reconciling wheel round **and nothing reports the loss**: the round record
exists, it is merely the wrong type, so no coverage counter fires. That is the worst failure
shape available — invisible, and it costs CALLS, which are the product.

`math/check.py merged-rounds` measures it corpus-wide, at the EPISODE level, because a merge does
not just make one round fat — it makes a whole round **disappear**:

- **78 of 6,394 episodes (1.22%)** are short of their season's modal wheel-round count.
- **16 of those (0.25%)** are corroborated by a fat or over-boarded toss-up. ep 66113 is one.

A short episode with no fat toss-up is more likely a genuinely short show (a special, a
pre-empted taping) than a merge, so **16 is the number to read**, not 78. The season norm is
the season's own mode rather than a typed constant: a fixed 4 would flag whole early eras and
a fixed 3 would hide modern merges.

**NOT REPAIRED.** Fixing a merge means re-splitting Phase 2, which changes how rounds are
built for the whole corpus and is the user's call, not the pipeline's. The agent's interim
choice — extract the swallowed round under the task file's own label so it still joins, with a
loud round note — is sound and costs nothing.

**Recorded because it nearly shipped as good news.** A first version of the detector also
tested `known_answers` and reported ZERO hits, *including on ep 66113, which demonstrably has
two*. That field is added by `export_for_extraction.rounds_for` when it joins `answers.csv`
and does not exist on a `structure.ndjson` round at all, so the check could never fire. A
clean zero from a signal that CANNOT fire reads exactly like an absence of defects.

## THE MONEY TARGET: 90% WAS NEVER REACHABLE — re-based 2026-09-28

`rand2` came in at **55.6% money `exact` (74 of 133 rounds)** against a stated target of
≥90%. Diagnosing all 59 non-exact rounds by cause shows the target was set without asking
what is derivable at all.

**The 7 `unreconciled` rounds are genuine arithmetic misses** — seven different players,
each "calls total N, recap states M". These are the real defects and they are 5.3%.

**The 52 `not_checked` rounds break down as:**

| cause | rounds | derivable in principle? |
|---|---|---|
| a call carries a wedge whose cash value the recap never states | 37 | **partly** — see below |
| `gapped` round, missing calls by definition | 9 | **never** — the calls are not in the source |
| solve lifted to the house minimum | 1 | yes, once the floor marker is wired |
| wheel fragment: the stated total covers BOTH halves (`carried_answer`) | 1 | **yes — a gate gap, not a data gap** |
| no G7 note at all (no comparable stated total) | 4 | never — nothing to compare against |

**The 37 blocked rounds, by the wedge that blocks them (unpriced calls):**

| wedge | calls | status |
|---|---|---|
| NO WEDGE — a call the recap gave no figure for | 14 | only via a uniqueness resolver (never built) |
| GIFT TAG | 10 | UNSETTLED, deliberately unpriced |
| prize / trip tags (`$10K TEXAS`, `WYNDHAM`, `BOSTON`, `ALASKA`, `SS`, …) | 12 | UNSETTLED — a **7-vote** claim cluster contradicts the current row |
| MYSTERY | 7 | **now largely settleable** — the flip is $10,000 flat as of today |
| ½ CAR | 5 | thin, 2 observations |
| TOP DOLLAR | 3 | varies by ROUND as well as era |
| WC | 3 | settled at $500/letter from S33; these are out-of-era or spend-vs-landing |

**So the ceiling, stated honestly:**

- **9 gapped rounds (6.8%) can NEVER reconcile** — the source omits the calls. That alone
  caps money `exact` at **93.2%**, so ≥90% left almost no margin for anything else.
- Another ~4 rounds print no comparable total. Cap ≈ **90.2%** — i.e. 90% required
  *everything else to be perfect*.
- The 14 `NO WEDGE` calls need a uniqueness resolver that does not exist.

**Re-based target: ~85% money `exact`, and it is gated on RULES work, not on extraction
quality.** Getting there means settling the prize/trip row (7 votes waiting), the gift tag,
and the ½ car — plus applying today's Mystery-flip verdict and wiring the `carried_answer`
and house-minimum markers into G7. **None of that is an agent-accuracy problem**: the
agents' arithmetic is right in 74 of 81 rounds G7 could examine (91.4%). The gap is rules we
have not settled, which is the honest thing for the number to be measuring.

## SHARD SIZE: bigger is cheaper, and the model that said otherwise was WRONG (2026-09-28)

Measured, one agent per arm, identical task inputs:

| episodes/agent | tokens per episode |
|---|---|
| 1 | 3.21M |
| 5 | ~2.02M |
| **10** | **1.38M** |

**A model fitted to the first two points predicted 2.34M at n=10 — 70% too high, and with
the sign of the effect inverted.** It assumed turns grow ~6.2 per extra episode and context
~36K, which is what the 1-vs-5 pair implied; in fact an agent handed ten tasks at once works
through them with far less per-episode overhead than a linear fit allows. **Two points do
not determine a curve, and the extrapolation was reported as a finding before it was tested.**

Cost is still falling at n=10, so the optimum is past it and untested. Worth ~20M to test
n=15 and n=20 before committing to a full run.

**Quality held at n=10**, on the same 10 episodes `rand2` already extracted: G1 100%, G12
100%, G7 91% against a 92% baseline, G6 97% vs 99% — and G6's 8 failures are the same count
as `rand2`'s, arising from ep66113's merged round rather than from new errors.

**Revised projections** at the n=10 rate: **6,377 episodes ~8.8B tokens**; **S34+
standard-only (1,721 episodes) ~2.4B**. The earlier 14.6B figure was computed at the n=5
rate and is superseded.

## DECISION FOR THE USER: may the Compendium's puzzle text be committed? (2026-09-29)

Wayoshi produced a Compendium export for the user on request — the route this project has
always said was the right one, after recording that the site itself must not be scraped.
**That is permission to USE. Nobody has asked about REDISTRIBUTION**, and `wheel-of-fortune`
goes public at release, so his puzzle text in a committed file would republish his data.

Everything so far is built to keep that choice open and reversible:

- `data/local/compendium/compendium_syndicated.csv` — his export, **gitignored**
- `data/local/compendium/answers_filled.csv` — our 48,220 rows plus **3,376 filled**, with a
  `source` column marking every row `recap` or `compendium`, **gitignored**
- `data/shared/answers.csv` — **UNCHANGED**, contains none of his text

**What the fill is worth, measured:** 3,376 answers we do not otherwise have — 1,389 wheel,
1,078 bonus, 643 toss-up, 266 speed-up. Critically it covers **314 of the 326 GRIDLESS
CROSSWORD rounds (96%)**, which today have neither an answer nor a board and are abandoned
outright — the single largest category of rounds the pipeline throws away — plus **169
Triple Toss-Up puzzles** still missing after the board-grouping fix.

**The options:**

1. **Ask Wayoshi whether the derived answers may be committed.** Cheapest and most likely to
   succeed; he has already been generous. Worth saying exactly what would be committed — a
   puzzle-text column for ~3,376 rounds, credited — rather than asking in the abstract.
2. **Keep it local forever.** Costs nothing today and works on this machine, but the filled
   answers never sync to the other two machines, so any analysis run there silently sees
   3,376 fewer answers. That asymmetry is a real hazard: the same script would produce
   different numbers depending on which laptop ran it.
3. **Commit only what is DERIVED and not his text** — e.g. hit-counts, letter sets, or
   board masks computed from a puzzle without storing the puzzle. Preserves most analytical
   value with no republication, but is more work and is a judgement call about what counts
   as derived.

**Recommendation: option 1, then 3 as the fallback.** Option 2 is the one to avoid, because
a machine-dependent dataset breaks silently rather than loudly.

Until this is decided, ANY pipeline step that would write his text into `data/shared/` must
stop and leave the value blank instead.

## PRIZE FOLDING IS A WEDGE QUESTION, NOT A PRIZE-PUZZLE ONE (measured 2026-09-29)

The Compendium's `PP` flag was expected to help settle folding. **It does not, and ruling
that out is the useful result.** Across all five runs, G7 failures with the fold signature
(stated figure exceeds the calls by $3,000 or more) split:

| | fold-shaped failures | other failures |
|---|---|---|
| prize-puzzle rounds | **2** | 8 |
| non-prize-puzzle rounds | **17** | 29 |

So the rounds whose figures fold a prize worth are overwhelmingly rounds where the prize
came off a **WEDGE** — a trip tag, a gift tag, a shopping spree attached to a letter call —
not rounds where it was won by solving a Prize Puzzle.

That is consistent with the house-minimum rule confirmed the same day: a Prize Puzzle
solver is paid their calls **plus** the prize, the two kept separate, so nothing folds. A
wedge prize is attached to a CALL, and the recapper rolls it into that round's figure.

**So the next move on folding is not the PP flag.** It is the explicit parenthetical the
recapper writes when a round figure folds — ep 31970's *"the PR solve for $11,650 (the
trip's worth seven grand)"* — which is a narrow parsing target rather than a rule question.
Note that example states the worth in WORDS, and only 15 rounds corpus-wide do that against
12,222 using numerals, so the parser needs the numeral form first and the word form as a
tail case.

## A NEW GATE FOR GRIDLESS CROSSWORDS: the interlock identity (found by an agent, 2026-09-29)

An extraction agent working the crossword batch found two checks on the Compendium word
sets that nothing in the pipeline does, and both are cheap and worth building.

**1. THE INTERLOCK IDENTITY.** For a crossword, the per-letter BOARD-CELL counts should sum
to `(total letters across the words) − (number of words − 1)` — the words share exactly one
cell at each junction. Measured over one 20-round shard it closed **on the nose in 17 of
20**. That is a genuine arithmetic oracle for rounds that have neither an answer nor a
grid, i.e. exactly the 314 rounds we could never check at all.

It is also a check on the WORD SET itself, not only on the calls: if the set were wrong or
incomplete the identity would not close. One flagged exception, **ep 163168**
(SURFERS/FLOATIES/FINS), shows only ONE interlock cell where three words should give two —
worth resolving before the identity is trusted as a gate rather than a diagnostic.

**2. THE UNNAMED-WORD CHECK.** The recapper routinely names the words the solver still had
to say. So the recorded hits should complete exactly the words he does NOT name, and leave
exactly the ones he does. That held in **18 of 20** rounds, and it is an EXTERNAL check on
the Compendium set sourced from the recap itself — ep 159592's calls complete INSURANCE,
PLANS and TIPS and leave MUG, against his "the last remaining word … MUG".

**Why these matter beyond crosswords:** every other gate we have needs an answer or a
board. These need neither. If the identity holds up on the full crossword set it would give
the pipeline its first oracle for a round type that has always been un-checkable, and it
came from an agent noticing an arithmetic regularity rather than from any rule in the spec.

## THE `holds_both_phases` DETECTOR MISSES ROUNDS (2026-09-29)

Three rounds in a 40-episode crossword batch hold BOTH a wheel phase and a speed-up phase
while carrying **no `holds_both_phases` flag**: ep 149264 `Round 4`, ep 152399 `Round 4`
(both reported by one agent) and ep 160534 `Round 4` (reported independently by another).
All three are typed `speed_up`, so the type names one phase and is wrong about the other —
which is precisely what the flag exists to fix.

The agents caught them from transition wording the detector does not match (*"the SPEED-UP
bell sounds just before he tried to buy a vowel"*, *"the leftover consonants worth $1,850
apiece"*), and in each case the board printed at the transition independently confirms the
boundary by showing exactly the wheel-phase hit set. One was corroborated a second way: a
`T repeat` inside the speed-up half is only explicable by a wheel-phase T.

**Why it matters:** G10 keys off this flag, and a mixed round with no flag has its wheel
half priced at the speed-up RATE, which silently discards the wheel values. The validator
currently reports G10 at 100% precisely because it only examines rounds that carry the
flag — so the misses are invisible to it, which is the same coverage-versus-pass-rate trap
this project keeps rediscovering.

**Rate: 3 in ~170 rounds, all `Round 4`.** Worth measuring corpus-wide against the
transition-board test the agents used, since that test needs no LLM: if a round's printed
transition board shows a hit set that is a strict subset of the round's hits, the round
holds both phases.

## THE COMPENDIUM FILL IS VERY GOOD BUT NOT INFALLIBLE — two defects in 80 rounds (2026-09-29)

The crossword batch extracted 79 gridless rounds against Compendium word sets. **The sets
were corroborated by the recaps in every round where the prose named the remaining words**
— 14/20, 18/20, 20/20 and 19/19 across the four shards, with no disagreement. That is a
strong result and it is why the fill is worth using.

**Two defects surfaced, and the difference between them is the lesson:**

1. **ep 174056: `BIRTHDAY` is spelled `BIRHTDAY`.** A transposition, so the letter MULTISET
   is unchanged and membership is unaffected. Harmless **by luck**. A transposition that
   added or dropped a letter would convict a correct round silently.
2. **ep 167546: the set is WRONG, and it matters.** `MOUSETRAP/STAPLES/FOOD/KEYS` is
   refuted three independent ways: a SCORING `$850 N` that no word contains; a `$1,500 P
   trio` needing three P cells where the set holds two (interlock can only LOWER a count,
   never raise it); and a `$3,500 D (NMC)` claiming no consonants remain while KEYS's K and
   Y were never called. **PENS** satisfies all three. Most likely a mis-joined row.

**So the fill needs its checks run, not its word taken.** Three are available and all are
cheap:

- **MEMBERSHIP** — every hit in some word, every miss in none. Catches the ep 167546 class.
- **THE INTERLOCK IDENTITY** — board-cell counts sum to `total word letters − (words − 1)`.
  Catches a set with the wrong number of letters.
- **COUNT CEILING** — a stated count may never EXCEED the letter's occurrences across the
  set, because interlock only merges cells. This is the sharpest of the three and it is
  what convicted ep 167546 on its own.

**Rate: 2 defects in 80 rounds (2.5%), one of them benign.** Worth running all three checks
across the full 314 before the fill is relied on, which needs no LLM and no extraction.

## PRIZE FOLDING: the discriminator is the WORDING (found 2026-09-29, implementation PARTIAL)

Folding has blocked the money axis for days, and an unconditional subtraction of the stated
worth made things WORSE in every run. An agent reading ten episodes end to end found why:
**the construction tells you whether the figure folds.**

| the recap writes | folds the prize in? |
|---|---|
| `$N cash & <prize>` | **YES** |
| `$N and a trip`, `$N ... worth $M` | **NO** — cash only |
| any STANDINGS figure | **YES, always** (already measured over 100+ transitions) |

It was clean across all ten episodes in that shard, and the constructions are frequent
enough to matter: **17,040 rounds use `$N cash & X`**, 12,221 state a `worth $M`, and in the
extracted trials **204 of 893 wheel/speed-up rounds carry both**, so ~23% of rounds are in
scope.

**IMPLEMENTATION IS PARTIAL AND THE EFFECT IS NOT YET MEASURED.** A first cut subtracts the
worth only when that player's stated figure is followed within 12 characters by `cash &`.
It moved exactly one run (`rand1` 70.1 to 70.9) and left five unchanged, because the match
is far too narrow: the figure has to be formatted identically to the transcribed amount, the
`cash &` phrase has to sit right beside it, and the prize's worth is often stated in the
EPISODE header rather than the round. So the near-zero result is evidence about the regex,
not about the rule.

**What a real implementation needs**, and none of it is hard:
1. attribute the `cash &` figure to a PLAYER, rather than matching on the amount string
2. look for the worth episode-wide, not only in the round's own prose
3. handle `$2K`-style abbreviations and the word forms (`seven grand`, 15 rounds corpus-wide)
4. keep the subtraction OFF for `and a`/`worth` constructions, which is the whole point

Worth doing before the full run: it is the largest single identified block on round-level
money, and unlike the wedge questions it needs no new rules, only parsing.
