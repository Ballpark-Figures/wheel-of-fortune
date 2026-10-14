# Letter-call extraction spec (Phase 3)

Single source of truth for the extraction pass. Agents are pointed at this file rather
than given an inline prompt, so a rule change is one edit instead of N drifting copies.

**The game's actual rules are in `math/RULES.md`, researched from Wikipedia and the
Wheel of Fortune History Wiki.** This spec encodes them. Earlier versions encoded
guesses inferred from recap prose, and several were wrong.

## WHICH ROUNDS EXIST IS YOUR CALL, NOT THE TASK FILE'S

**If the task carries `episode_text`, that is the whole recap and it is the authority.** The
`rounds` list is then our SPLITTER'S guess at the round boundaries — a hint, labelled
`splitter_hint` in the task — and you are expected to correct it:

- **Read `episode_text` and report the rounds YOU find, in order**, each with its heading
  copied **verbatim** from the page, decoration and all: `MILLION DOLLAR BONUS ROUND #6`, not
  a tidied `Bonus Round`. The heading is how your round is matched back to ours.
- **A round missing from the hint is still reported, and it is KEPT.** It no longer has to
  match a slot in the task file. It is recorded with `round_source: "recovered"` so that
  nothing mistakes it for independently checked, and a failure row names it so the splitter
  gets fixed — but its calls go into the dataset either way.
- **A hint round the page does not support goes in `notes`, not into invented calls.** The
  splitter errs generous on purpose: an over-split is visible to you, whereas a round it
  absorbs is invisible to everyone. One known case is a retro recap's section heading,
  `Debut of the Jackpot Round (Sept. 16, 1996)`, whose body is the episode's contestant bios.
- **`suspect_headers` on a hint round is where to look first.** It lists lines inside that
  round's prose that look like headings our splitter could not parse, and an absorbed round is
  usually sitting under one of them.

**Why this is the spec and not a nicety.** Until 2026-10-01 the splitter decided which rounds
existed, and a heading it did not recognise did not produce a short round — a round's body
runs to the next *recognised* heading, so the unrecognised one silently extended the round
ABOVE it. 262 real rounds were absorbed that way, 214 of them bonus rounds, and because they
never reached a task file no gate could fire on them and nobody reading only the slices could
see them. Where an agent did recover one from prose, the validator discarded every call in it
for failing to match a label. Both of those are fixed; what remains necessary is that the
reader, not the pattern, decides what is there.

(Without `episode_text` the task is the older sliced form: each hint round carries its own
`prose` and the boundaries are fixed. Everything below applies in both modes.)

## The job

For each task file, **extract EVERY round.** A `wheel` or `speed_up` round gives the ORDERED
sequence of letter calls, which is the bulk of this file. A `toss_up` gives its BUZZES and a
`bonus` gives its picks and outcome — both shapes are specified under "TOSS-UP and BONUS
rounds" below, and both used to be skipped, which was a mistake worth understanding before
you start. `puzzler` rounds (7 in the whole corpus) can still be skipped.

Write one result file per episode, immediately after extracting it, to
`<WORKDIR>/results/<agent>_task_<episode_id>.json`. Do not batch writes to the end;
agents do get killed mid-run and a written file survives.

## Output schema

```json
{"episode_id": 100441, "agent": "alpha",
 "rounds": [{"label": "Round 1", "calls": [
   {"player": "Liz", "letter": "S", "value": 1800, "value_form": "leading",
    "count": 3, "outcome": "hit", "penalty_waived": false},
   {"player": "Lee", "letter": "T", "value": 900, "value_form": "trailing",
    "count": 0, "outcome": "miss", "penalty_waived": false},
   {"player": "Kim", "letter": null, "value": null, "value_form": null,
    "count": 0, "outcome": "bankrupt", "penalty_waived": false}]}]}
```

**TEAMS NAMED BY COLOUR: `team_colours` and `intro_order` (episode level, 2026-10-09).**
Some team weeks' recaps (S26) call teams `the yellow girls`, `reds`, `blue` where the
standings use names. When they do, add two top-level fields beside `rounds`:
`"team_colours": {"red": "Boys", "yellow": "C&M", "blue": "C&B"}` and
`"intro_order": ["C&M", "C&B", "Boys"]`, using the SAME labels as your calls' `player`.
- **Stage order is red, yellow, blue, and control passes in that order**, so the team that
  plays right after red is yellow, and so on. Use any colour the recap names, and the turn
  order around it, to pin each team's colour.
- **`intro_order` is the order the recap introduces the teams**, which starts with the first
  toss-up's winner and then goes round in that same red, yellow, blue order. Record it as
  printed; the validator checks that your colours are a rotation of it and REFUSES a map that
  is not.
- Omit both when the recap never uses colours. Never guess a colour no evidence pins.

**A RECAPPER'S ASIDE IS NOT A CONTESTANT'S ANSWER (2026-10-12).** `(definitely not 'I'LL
START ON IT TOMORROW')`, `word, sir?!` and similar are the recapper joking about what the
answer is not. Record a `wrong_solve` only when the prose says a CONTESTANT gave that answer.
Two census1 shards (n1701, n1817) recorded such asides as wrong solves.

`outcome` is EXACTLY one of:
`hit`, `miss`, `bankrupt`, `lose_a_turn`, `solve`, `wrong_solve`, `repeat`,
`buy_vowel_hit`, `timeout`, `gap`.

**`count` on a `repeat` is 0.** The letter is in the answer, so the literal
"true occurrence count" reading would say 2 or 3 — but a repeat reveals nothing and earns
nothing, and a nonzero count beside a `trailing` figure makes downstream multiply out
money that was never paid. Put the letter's real count in a `note` if it is interesting.
Two agents chose 0 and both asked for this ruling.

**A REPEATED VOWEL STILL COSTS $250; a repeated CONSONANT costs nothing.** Buying a vowel is a
PURCHASE and the contestant paid whether or not the letter was already up. `count: 0` is still
right — a repeat reveals nothing — which is exactly why the charge is FLAT rather than
per-letter, and why it was invisible for so long: with `count: 0` and no value, nothing in the
schema distinguished a vowel repeat from a consonant one. Three shards found it independently
with exact closes, and it measures cleanly over the whole extracted corpus: of the player
figures in a round where that player repeated a letter, **nine close only with the vowel repeat
charged and zero close only at $0**, with 19 consonant-repeat cases agreeing either way as a
control. The free-vowel conditions apply as they do to a purchase: a Speed-Up or FREE PLAY
vowel costs nothing. **You do not record the charge — the validator applies it. Just record the
`repeat` with its letter.**

`timeout` is the sixth turn-ender in RULES.md — the contestant took too long. It is NOT
the LOSE A TURN wedge and must not be recorded as one, or it corrupts wedge statistics.

**A DISQUALIFICATION FOR AN ILLEGAL VOWEL BUY is `outcome: "miss"`, `letter: null`.** Buying
with less than $250, or trying to buy after spinning, ends the turn and reveals nothing. Put the
vowel and the reason in the call `note`. It is NOT a `timeout` (nobody ran out of time) and
NOT a `buy_vowel_hit` (nothing was bought, so no $250 is charged). The letter stays null even
when the page names the vowel, because the vowel may well be in the answer and a `miss` whose
letter is in the answer reads as a contradiction. Census1 readers recorded this case two
different ways in batch n21 (2026-10-14); this is the one way.

Each ROUND carries `"ordering"` (RULE 0) and, where they apply, `"speed_up_rate"`
(the per-consonant figure as written, for a speed-up that states one), `"note"`, and
`"prose_answer"` — the answer as the prose states it, required whenever the task file
gives no `known_answer` (see RULE 5) — and `"crossword_words"`, the word SET of a
Crossword round when the prose names it (RULE 5), and `"stated_totals"`, the
round-money figures the recap itself states (RULE 1). Each CALL may carry
`"inferred"`, `"wedge"`, `"token_used"`, `"phase"` (`"wheel"` or `"speed_up"`, in a
round that contains BOTH) and `"note"`.

## REPORT WHAT CONTRADICTS A RULE, AND WHAT NO RULE COVERS — do NOT infer the rule

**You apply the rules in this file and in `RULES.md`. You do not write them.** When a round
does not fit, the deliverable is the OBSERVATION and what it contradicts — never a
replacement rule. Adjudicating a rule needs the whole corpus, which you cannot see, and the
failure mode is specific and has happened: an agent found two rounds where a prize wedge
needed $500 for one letter and reported "prize wedges pay $500 per letter." Its arithmetic
was right. But 14 other prize tags derive exactly $0, eight of them on multi-occurrence
calls, so the conclusion was wrong from two correct observations. **Had it reported the two
observations as contradictions, both would have been kept and neither would have misled.**

### THE TWO CLAIMS WE ALREADY HAVE — do not spend a round re-deriving these

**`prize / trip` and `gift tag` are SETTLED. Check `RULES.md`'s wedge table before filing
against either.** Measured 2026-10-01 across every extraction run to date: **82 of the 208
contradictions ever filed — 39% — are about those two rules**, 55 episodes across 22 shards on
the prize wedge alone. Almost none of that was new information. The example below used to
quote `"prize/trip pays no per-letter cash"` as its rule string, and shards copied it
verbatim, so the spec's own illustration became the most-filed claim in the corpus.

- **Prize / trip**: `$0` per letter before S30, **`$500` PER LETTER from S30** (published;
  re-measured 2026-10-07, 46 rounds to 0 and 38 to 0), plus the prize's own worth as a
  separate quantity. **The 1/2 CAR / 1/2 KIA plates are different: `$500` per letter from
  S29**, the season they arrived (40 rounds to 3). Settled and wired.
- **Mystery Wedge face**: **`$500` PER LETTER before S22, `$1,000` from S22** — the boundary
  is stated outright in the corpus (ep62665, the S22 premiere: *"the Mystery Wedges increased
  from $500 to $1,000"*). A flip is a separate question and is NOT settled.
- **Wild Card landing**: `$0` before S30, **`$500` per letter from S30**.
- **Jackpot letter**: **`$0` before S24, `$500` PER LETTER from S24**; the landing also adds
  to the pot, and the wedge is DEFUNCT after S30, so a `JACKPOT` tag at S31+ is an extraction
  error. The `$500` half is THIN — `RULES.md` carries an open-question section saying it was
  marked settled on 2 observations — so a close either way is still worth filing. The pot is
  won only if the solve is **the very next action** after the Jackpot letter; "in the same
  turn" is NOT enough, and that wording cost five shards a contradiction each.
  - Written here as a bare `$0` for one commit, with no boundary — **the same missing-era
    defect this section was just fixed for, reintroduced while fixing it.** A census1 shard
    produced three exact closes at `$500` (S25, S25, S30) within the hour.
- **House floor**: **`$500` before S23, `$1,000` from S23**; the TEAM doubling to `$2,000`
  applies from S23 only. The floor does not apply to a solve that delivers a prize.
  - **A STATED figure ALWAYS beats the era lookup — transcribe it and do not "correct" it.**
    `RULES.md` records **six stated `$1,000` floors at S20 and S22**, which may be a doubled
    `$500` team floor in the old era or an early use of the modern figure; it is an open
    residual and the gate is unaffected because a stated figure wins. A census1 shard made
    it seven (ep72739, an S22 two-person FAMILY WEEK stating `bumped to the $1K house
    minimum`), so **this is a KNOWN residual, not a new finding** — record the figure and
    skip the claim unless you can discriminate the two readings.

- **Gift tag — ERA-SPLIT, and this line used to omit the boundary.** **PRE-S30: a flat
  `$1,000` certificate with NO per-letter cash. FROM S30: `$1,000` of tag worth + `count` ×
  a `$500` space.** Both published, both wired. Deliberately NOT priced in the validator, so
  a tag round still reads `unreconciled` — that is expected and is not itself worth a claim.
  - The S30+ half alone sat here labelled "Settled" while `RULES.md`'s wedge table carried
    both eras, so a shard reading this file for a pre-S30 episode was told the wrong rule.
    Two census1 shards filed it as a contradiction at S17–S23 and were RIGHT to.

- **Big Money wedge — PUBLISHED (looked up 2026-10-03).** A Mystery-Round wedge whose screen
  cycles **$5,000 / $7,500 / $25,000 plus a LOSE A TURN and a BANKRUPT face**. The cash values
  are paid **FLAT, not multiplied by the letter count**, and once any of them is claimed the
  space pays **`$1,000` per letter for the rest of the round**. 205 rounds corpus-wide, 77 of
  them at S25.
  - **So `LaT via BM` and `BANKRUPT via BM` are the wedge working as designed, not a
    landmark.** A shard reasoned that a LOSE A TURN is its own wheel space so `BM` had to be
    only the nearby landmark, and left `wedge` empty; the published rule says the wedge
    CONTAINS those faces, so `wedge: "BM"` belongs on the call.
- **Red-Letter Puzzle — PUBLISHED (looked up 2026-10-03).** Ran from **late 1993 to
  1995-02-08**. Red letters inside a solved answer spell a short word (4–7 letters); after the
  solve the contestant had five seconds to unscramble them for **an extra `$1,000`**, with the
  rest of the board's letters switched off. 26 rounds carry the phrase, 20 of them at S10–S12,
  which is the aired window; the 6 later ones are references rather than the mechanic.
  **Record it in `category_bonus` with `"kind": "red_letter"`** (and the unscrambled word in
  `question`), the same shape as any other bonus, so the standings check banks its money; the
  `kind` keeps it out of the category-bonus era series, which it would otherwise skew to $1,000.
  A missed one is an attempt with `paid: false`, as usual. Do not use `second_puzzle`: the red
  letters are part of the same board, not a second puzzle.
- **"Multiplier" is TWO DIFFERENT THINGS and only one is a wedge.** The **S43 DraftKings Casino
  Multiplier Tournament** is a real promotion (random multipliers up to 5x, plus 2x/3x/4x in
  the Bonus Round) and accounts for 11 of the 31 rounds mentioning it. The other 20, at
  S28/S29/S31/S36, look like the recapper's own NOTATION rather than a wedge — `two T's for an
  x7 multiplier`, `three R's for a x6 multiplier`, where x*N* reads as a `$N00` space and the
  "multiplier" is the letter COUNT multiplying it. **That reading is a HYPOTHESIS and is NOT
  confirmed** — it needs one round's arithmetic to close on it before anything prices it. Until
  then treat a pre-S43 `xN multiplier` as an unpriced landing and say so in the note.

**EVERY ONE OF THOSE IS ERA-SPLIT, and this corpus runs S10–S44.** A rule quoted here without
its boundary is the single most expensive defect in this file: `RULES.md` records that one
stale wedge row "cost 27 episodes of claims across many shards, every one re-deriving the same
answer". If a value here disagrees with `RULES.md`'s wedge table, **`RULES.md` wins** — it is
the table these were adjudicated into.

A genuine contradiction of either is still worth filing. Re-deriving the settled value from
one round is not, and a `rule` string copied from an example is the tell.

### THREE MORE THINGS ALREADY SETTLED THAT SHARDS KEEP RE-DERIVING

Promoted here from a run brief on 2026-10-04 because **the brief lives under `data/local/`
and is therefore GITIGNORED** — these three rules survived the session but not the machine,
which is the wrong shape for a rule.

- **The "prize folding depends on the WORDING" hypothesis is REFUTED.** It is tempting and
  it is wrong: a round figure written `for $N cash & <prize>` does NOT fold more often than
  `for $N and the <prize>`. Measured corpus-wide, S21+ shows **38 folded with `CASH_ONLY`
  wording against 49 folded with `COMBINED`** — both wordings on both sides.
  `check.py prize-folding` prints the cross-tab precisely so the refutation stays visible.
  What IS true: **S21+ folds** (87 of 88 decided transitions), **S10–S15 is genuinely MIXED**
  (16 folded / 26 separate, so no single rule and no money claim should rest on folding
  there), and **S16–S20 folds MOST of the time but not always**: census1 readers of batches
  n20–n21 (2026-10-12/14) repeatedly found `$N cash & <prize>` figures, solve and `lost`
  figures and `BANKRUPT TRASH` totals alike, that close exactly only with the prize worth
  inside, and at least one that keeps it separate. So record the figure as written, say in the
  `note` which reading closes, and file NO claim for an ordinary fold here: it is settled.
- **`DOUBLE PLAY` IS PRICED since 2026-10-14.** A letter called on the DP landing is `wedge: "DOUBLE PLAY"` and pays $0 (it collects the token). The call that SPENDS it carries `token_used: "DOUBLE PLAY"` and the stated SPIN, verbatim -- for `$200 x 2` that is `$200` -- and the validator doubles it. Do not double it yourself. If the recap printed the already-doubled figure, transcribe that; the validator tries both readings. S13 only.
- **`BANKRUPT TRASH` IS A USEFUL ORACLE WITH KNOWN OMISSIONS.** Shards correctly use the
  episode's aggregate to pin Bankrupt figures the prose never states — but two shards
  independently found it **short by exactly one Bankrupt's holdings** (ep113285 by $350,
  ep496 by $50), with the stated total equalling the sum of the OTHER Bankrupts. So before
  deriving from it, check it accounts for every Bankrupt the prose narrates; if it does not,
  say so in the note and leave the figure unstated rather than deriving a wrong one.



### Write a `claims.ndjson` beside your results

One JSON object per line, in `<WORKDIR>/results/claims_<agent>.ndjson`. Three kinds:

```json
{"kind":"contradiction","episode_id":160876,"round_label":"Mystery Round",
 "rule":"RULES.md wedge table: <quote the row you are contradicting>",
 "observed":"the only unpriced call is one T on the COLLETTE prize wedge",
 "arithmetic":"$550 R + $650 B + $1,300 N pair - $250 E buy = $2,250 against a stated $2,750; gap $500 over one letter",
 "confidence":"certain"}
{"kind":"gap","episode_id":174156,"round_label":"Mystery/Crossword Round",
 "observed":"calls carry (DL) and (TL) markers; no rule covers a letter multiplier",
 "arithmetic":"$850 C (DL) reconciles only as 850x2 within the stated $3,400",
 "confidence":"certain"}
{"kind":"source_defect","episode_id":112500,"round_label":"Round 1",
 "observed":"the board shows N where the answer has B; the two cannot both be right",
 "confidence":"certain"}
```

| field | meaning |
|---|---|
| `kind` | `contradiction` (a rule exists and this round defies it) · `gap` (no rule covers this) · `source_defect` (the recap contradicts itself) · `confirms` (an exact close supporting a rule marked UNSETTLED; added 2026-10-11 — readers had been filing support as `contradiction` or `gap`) |
| `rule` | required for `contradiction`: quote or cite what is contradicted |
| `observed` | what the round actually shows, in one sentence |
| `arithmetic` | the closing calculation where there is one — this is what makes a claim checkable |
| `confidence` | `certain` · `probable` · `unsure` |

**Do NOT file a claim that only confirms a SETTLED rule** — the Jackpot letter at $500 from
S24 is settled (about 30 exact closes in census1 n14-n15, none against), so a close that fits
it needs no claim. `confirms` is for rules still marked unsettled.

**There is deliberately NO field for a proposed value or a proposed rule.** If you find
yourself wanting one, that is the signal to write a `contradiction` instead.

**Do report the same thing twice if you see it twice** — in different rounds or different
episodes. Repetition across independent observations is the strongest evidence available, and
it is what separates a real rule from a coincidence. Two agents independently filing the same
contradiction is worth far more than one agent asserting a rule.

**Still use the round `note`** for anything specific to that round's extraction. A claim is
for something that should change a RULE; a note is for something a reader of that round needs.

## RULE 0 — say how certain the ORDER is

The sequence is the product. A consumer must be able to tell an exactly-ordered round
from one with a hole in it, so **every round carries `ordering`**:

- **`"exact"`** — every call is present and in the order it happened. The default.
- **`"gapped"`** — the calls given are correctly ordered, but a stretch is MISSING and
  its position is known. Emit a marker in the sequence where the hole is:
  `{"player": null, "letter": null, "value": null, "value_form": null, "count": 0,
  "outcome": "gap", "penalty_waived": false, "note": "NULL CYCLE, ~3 calls"}`.
  **`LEFT IN` MEANS THE OPPOSITE — that round is `exact`, not `gapped`.** A null cycle is
  a rotation in which nobody gained, and the recapper notes whether the broadcast CUT it
  or KEPT it. `S (NULL CYCLE LEFT IN)`, `a null cycle has been left in`, `A null cycle
  for the last three duds listed was left in` all say the calls ARE in the prose in front
  of you — usually because he then names every dud in the cycle. Marking such a round
  `gapped` downgrades a complete record. 7 rounds corpus-wide say this, against 704 that
  describe a genuine cut. An agent checked one four independent ways before keeping it
  `exact`: all three duds named with their players, the `DUDS:` line listing exactly
  those and no more, the final board's revealed letters matching the hit set exactly, and
  an unbroken eight-run rotation that a missing cycle would have broken.
  **It is the CUT that means a gap, not the phrase "null cycle".**

  **A `NULL CYCLE` is the commonest wording**, but the trigger is ANY note that a
  stretch went unrecorded, however the recapper phrases it: `NULL CUT`,
  `NON-NULL CUT?`, `possible unknown edit`, `there was an audio cut between the R and
  N calls`, `possible null cycle`. If the prose says something is missing and says
  roughly where, that is a gap. It affects 653 rounds, which average 7.1 player runs, so discarding the
  whole round throws away roughly seven good runs to avoid three missing calls.
  **Do NOT mark a null-cycle round unclear. Extract it, and mark the hole.**
- **`"uncertain"`** — the calls are right but their ORDER is not fully determined,
  e.g. `"All ladies: struck out w/ S, L, and N, respectively"` names three misses
  whose assignment to players comes from rotation rather than from the prose.

And **any call whose player, outcome or position you DERIVED rather than read** gets
`"inferred"`, **always a LIST of strings** (one call can derive more than one field),
drawn from `"player"`, `"outcome"`, `"letter"`, `"count"`, `"order"`. Write
`["outcome"]`, never `"outcome"`: a mixed-type field is unparseable. Omit `inferred` entirely when the call is read from the prose.

Derived is fine and often certain — a Bankrupt read from "MDW's right side" is sound.
But the consumer must be able to separate it, so mark it every time.

**What counts as derived.** `inferred` exists to tell a consumer WHERE TO BE LESS
CONFIDENT. So it marks only values that came from something other than **the prose or
the answer**. Those two are first-class sources:

- the prose states it — a figure, a count, `(DUD)`, `R for rats`, `BANKRUPT`, a solve
- **the ANSWER determines it** — membership is deterministic, so a bare letter whose
  hit/miss follows from whether it occurs in the answer is CERTAIN, not inferred

Everything else is derived, and gets the flag naming the field:

| situation | inferred |
|---|---|
| `$700 N`, `three A's`, `T (DUD)`, `S for sorry` | no — prose states it |
| a bare letter in a speed-up; a letter with only a trailing figure | **no** — the answer settles it |
| `MDW's right side`, `flipped...oops` read as a Bankrupt | `["outcome"]` — from wheel layout/idiom |
| a player assigned from rotation because the prose said "respectively" | `["player"]` |
| a letter reconstructed from the board because the prose dropped or mistyped it | `["letter"]` |
| a count taken from the answer because the prose miscounts or shares one figure across two letters | `["count"]` |

**`count` is the letter's TRUE occurrence count in the answer, not the prose's
number.** The answer is deterministic, so where a recap says "three E's" and the
answer holds four, record **4** and flag `["count"]`. Measured agreement between
recorded counts and the answer is 99%, and every disagreement found traced to a WRONG
ANSWER attached upstream rather than to a miscount -- which is why the validator now
treats a count mismatch as a signal that the round's answer is suspect.

**Reading this as "a bare or trailing-only call is inferred" flags over 40% of all
calls, which makes the field useless** — it stops discriminating. Under the rule above those calls are NOT inferred, because the
answer decides them with certainty, and the flag returns to marking the genuinely
shakier values.

RULE 1 says the ANSWER decides hit versus miss. That is what makes such a call
CERTAIN. It is not what makes it derived.

## RULE 1 — a dollar figure does NOT tell you whether the letter hit

Three notations, measured across the corpus:

| Notation | example | instances | miss rate | `value_form` |
|---|---|---|---|---|
| figure BEFORE the letter | `$900 T`, `$1,800 S trio` | ~70,000 | 2.2-3.7% | `"leading"` |
| `for $N` AFTER the letter | `two R's for $1,200` | 12,325 | 2.0% | `"earned"` |
| parenthetical AFTER | `T ($900)` | ~2,200 | **23.9-34.1%** | `"trailing"` |

`leading` is the wheel space landed on. `earned` is money won for that call. **Both are
reliable hits.** `trailing` is the wheel space landed on regardless of outcome — about
one in four is a MISS.

**TWO FIGURE-FIRST FORMS, AND THEY MEAN OPPOSITE THINGS. Read the count, not the
position.**

| form | example | meaning | `value_form` |
|---|---|---|---|
| count as a WORD after the letter | `$1,800 S trio`, `$5K T pair` | a TOTAL for the call | `"leading"` |
| count in PARENTHESES after the figure | `$550 (2 T's)`, `$900 (5 N's)` | PER LETTER | `"trailing"` |
| letter first, figure in parentheses | `T ($900)` | PER LETTER | `"trailing"` |
| a token plus a figure, `w/` the letters | `Free SPIN + $600 w/ two M's` (S25-S26) | AMBIGUOUS — the round's stated figure decides | `"leading"` if a total, `"trailing"` if per letter; `wedge: "FS"` |

**The `Free SPIN + $X w/ N letters` form has NO fixed meaning.** census1 n14 found three
rounds closing only as a TOTAL (ep1241 Mystery, ep1355, and ep1246 Round 1, impossible per
letter), and this row briefly said "total". n15 then found ep156915's `2 K's for FS + $300`
closing only PER LETTER beside ep156867's `2 S's for FS + $600` closing only as a total.
So use the round's stated figure to choose, say which closed in the call's `note`, and
leave `value_form` null when nothing decides it. (Corrected 2026-10-10.)

The word form is confirmed as a TOTAL by two discriminating closes an agent found in this
random sample: `$5K T pair` in ep 112500 (S17) overshoots by exactly $5,000 read per
letter, and `$1K T pair` in ep 31093 (S35) likewise. So `$1,800 S trio` and
`$550 (2 T's)` are NOT the same convention, and an earlier version of this spec grouped
them as "figure-first, so `leading`" and got the parenthetical one wrong.

**`$N (count X's)` IS `trailing` — PER LETTER — NOT `leading`. This REVERSES an earlier
ruling in this spec, which was wrong.** `$550 (2 T's)`, `$900 (5 N's)`, `$3,500 (4 O's)`:
the figure is the SPACE and each letter pays it. This is the itemised house style of
S39-S43 and it appears 431 times across 101 rounds, S14 to S43.

The decisive test is whether the implied space is a REAL WHEEL SPACE for that era:

| | cells |
|---|---|
| **only PER-LETTER gives a real era space** | **281** |
| only the TOTAL reading gives a real space | **2** |
| both give a real space (undecidable) | 192 |
| neither — a wedge, a prize, or a gap in the space table | 4 |

Where the test discriminates, per-letter wins **99.3%**. The total reading routinely
implies spaces that do not exist: `$650` over 5 letters would be a $130 space, `$700` over
3 a non-integer.

*That `neither` cell was 35 until the `left behind` construction below was separated out,
and the collapse to 4 is itself the strongest evidence here: once the cells that are not
calls stop being counted as calls, the per-letter reading explains essentially every
remaining one. A residue that large was the tell that the sweep was still mixing two
different things together.* Two extraction agents reached the same conclusion independently from
whole-round arithmetic — eight stated figures across ep 97672 (S22) and ep 125816 (S40)
close EXACTLY per letter and not one closes as a total.

*How this was nearly settled backwards, which matters for the next such question: an
earlier sweep of mine asked only "does either reading's figure appear anywhere in the
round" and reported the TOTAL reading ahead 29% to 7% — with 64% matching neither, which
should have told me the sweep was measuring nothing. The wheel-space test is sound because
it appeals to a fact from OUTSIDE the round.*

**Caveat on those miss rates, and it is not resolved:** at least one recapper writes a
parenthetical after EVERY call as house style, hit or miss. Tag as written, but the
pooled rates above are probably author-confounded. Never treat `trailing` as evidence
about an individual call — only the answer decides.

**AND THE SAME CONFOUND REACHES `leading`, which the table's 2.2-3.7% does not reflect.**
The ITEMISED style writes a figure on every call including duds — `$700 (C)`, `$500 (S)`,
`$900 (T)` are all misses in ep 125816 — and an agent measured roughly **30% misses** in
that one episode's figure-first calls, an order of magnitude above the pooled rate. 100
rounds are written this way (859 such cells), split evenly between S39-S44 and earlier, so
this is not one author in one era. **Treat NO `value_form` as evidence about whether a
call hit.** Only membership in the answer decides, which is what RULE 5 already requires.

**A BARE FIGURE-FIRST CALL WITH NO COUNT WORD IS DECIDED PER ROUND, AND A GATE DOES IT.**
`$900 D` where D occurs twice, with no `pair`/`trio` and no parenthesis: RULE 1's table does not
cover it, and an agent correctly reported that the same shape resolves DIFFERENTLY in different
rounds — `$900 D` (S37) is PER LETTER while `$1,700 P` (S41) is a TOTAL, each forced by its own
round's arithmetic. So there is no fixed `value_form` for the shape.

**Tag it as you read it and let G12 arbitrate.** The space-set oracle decides per round from the
season's wheel values, and it independently reproduces both of those agent resolutions. If your
reading contradicts the only admissible one, G12 will say so with the arithmetic — which is
better than this file guessing a convention that does not exist.

**Decide hit vs miss ONLY by membership in `known_answer`.** Money is never evidence.

### RULINGS THE EXTRACTION AGENTS ASKED FOR — read these, they are all real cases

Each of these came from an agent hitting a case this spec did not cover and having to guess.
Where an agent's guess was right it is now the rule; where the spec was self-contradictory
that is said outright.

**A TRANSCRIBED `-$250` VOWEL CHARGE.** RULE 4 says a vowel buy is `value: null` "because the
$250 is a rule constant, not something the recap wrote" — and **that justification is false for
a whole notation family.** The S39-S43 itemised style writes it: `-$250 (O)`, `-$250 (3 A's)`.
The RULING stands (`value: null`, `outcome: "buy_vowel_hit"`) but for a different reason: the
charge is per PURCHASE, not per letter, so `-$250 (3 A's)` is still one $250 charge and storing
the figure invites multiplying it by 3. **Never record a negative value.**

**`$N <count-word> of <letter>'s` IS A TOTAL** — `a $1K pair of F's`. The tables covered
`$5K T pair` (count-word after the letter, TOTAL) and `three $5K C's` (count before the figure,
PER LETTER); this figure-count-letter shape is a third one. It is a TOTAL: read per letter it
implies a $1,000 ordinary space S33 did not carry, and the round closes to the dollar as a
total. `value_form: "leading"`.

**`at $N apiece` ON A WHEEL CALL IS PER LETTER** — `a T and two H's at $600 apiece` →
`value_form: "trailing"`. **The trap:** "apiece" appears in this file's `speed_up_rate`
phrasings, so an agent pattern-matching on the word alone can file a WHEEL figure as the
round's rate. The rate phrasing needs `consonants … worth $N apiece`; a figure attached to
NAMED LETTERS is that call's value.

**THE 1994-2008 $10,000 WEDGE** is a wedge and belongs in the vocabulary: `wedge: "$10K"`.
Distinguish it from `$10K's left side`, which is the one-peg BANKRUPT beside it.

**A CORRECT ANSWER GIVEN AFTER THE BUZZER** banks nothing and is not a wrong solve. Use
`outcome: "timeout"` with `inferred: ["outcome"]`, and keep the figure OUT of `stated_totals` —
it is money nobody kept.

**A MYSTERY-WEDGE FLIP THAT BUSTS NEEDS TWO CALL ENTRIES.** `one M on MW near $650 and risks
$3,400...ZERO` holds a real HIT that the board requires, and then a Bankrupt. Emit the lettered
`hit`, then a separate `bankrupt` with `letter: null` and `inferred: ["outcome"]`. Merging them
DELETES the hit — the same class of data loss as a `wrong_solve` swallowing a miss. File the
lost money as `kind: "lost"`, not `at_risk`: a Bankrupt took it irreversibly, and `at_risk`
puts a reconcilable figure in a bucket G7 does not check.

**AN EXPRESS-RUN CALL INVOLVED NO SPIN.** `wedge` means what a spin LANDED on, and there is no
spin during a run — so tagging every run call `wedge: "EXPRESS"` invents spins for wedge
statistics. Set **`spun: false`** on run calls and put `EXPRESS` on the LANDING call only.
Do NOT tag the run's VOWELS: an Express vowel still costs $250, and marking it EXPRESS invites
downstream to price it at $1,000.

**A SPONSOR-NAMED GIFT TAG:** record `wedge: "GIFT TAG"` and name the sponsor in the call
`note`. 4,368 of the 5,382 gift-tag mentions are sponsor-named (`Maui Jim gift tag`), and the
cash join now normalises them — but the canonical form is what makes the round joinable, and
`BNBFINDER` alone is not recognisable as a tag.

**`unclear: true` COSTS THE WHOLE ROUND ITS CALLS, so use it ONLY when the CALLS are
unreadable.** A crossword whose word set is incomplete still has a readable, reconcilable call
sequence, and an agent correctly noted that throwing 11 good calls away to signal a missing
ANSWER is the wrong trade. So: omit `crossword_words` (a partial set is worse than none),
extract the calls normally, and say in the round `note` that no word set was recoverable. The
gates that need an answer will go n/a by themselves.


#### THE FLOOR DOES NOT REACH A SOLVE WHERE THE SOLVE ITSELF DELIVERS A PRIZE
(generalised 2026-10-02 from "a PRIZE PUZZLE solve"; **narrowed again 2026-10-03** from
"THE SOLVER TAKES A PRIZE — ANY PRIZE", which was too loose — see the correction below)

**THE TEST IS THE PRIZE TAKEN *ON THAT SOLVE*, NOT A PRIZE THE SOLVER HAPPENS TO HOLD.** A
shard filed this as certain and it is right: at ep146784 Casey solves the Mystery Round *"for
the house minimum"* on $600 of calls **while already holding a Greenbrier tour he won in Round
1** — and he was paid the full $1,000. A prize already banked from an earlier round does not
suppress the floor, because the floor tops up what THIS round paid. "ANY PRIZE" was meant to
widen the rule past the Prize Puzzle FORMAT; read literally it widened it past the round, which
is a different and wrong claim.

**The exception is about the PRIZE, not about the round's format.** Two shards filed it three
times independently, each fully pinned by the standings: an S22 team solved a *Jackpot* Round
with $0 of cash — their only call was on a Hawaii prize wedge — and were credited no floor at
all; an S24 solver took $150 of cash plus a trip off a prize wedge in an *ordinary* round and
the standings add exactly $150, leaving no room for an $850 top-up; and a third of the same
shape. None of those is a Prize Puzzle, so the narrow wording could not account for them.

**MEASURED over every round in the extracted corpus whose prose says a minimum applied —
i.e. where the floor DEMONSTRABLY fired: the solver had taken a prize in 3 of 182 cases (2%).**
179 of 182 floor-firing rounds have a prize-free solver. Together with the 13-of-16 Prize Puzzle
figure already recorded, the rule is the general one.

**The three exceptions are named rather than explained away** — ep491 (S29), ep96865 (S39) and
ep1644 (S30), all Mystery Rounds, two of them involving a ½-car plate. Worth a read; not enough
to move the rule.

**What this does NOT say, and the distinction cost a wrong measurement before it was spotted:**
"a prize somewhere in the round" is not the test — a prize in ANOTHER player's hands occurs in
38 of those 191 rounds and does not stop the solver's floor. It is the SOLVER's own prize that
suppresses it. Nor is a sub-floor solve by itself evidence: 80% of no-prize sub-floor solves
show no floor either, because the floor is not an automatic top-up — it fires only where the
recap says so.



A Prize Puzzle solver is paid their calls **plus the prize**, with NO $1,000 top-up. Confirmed
against the standings on **13 of 16** post-S23 cases, **0** the other way, and discriminated by
a solver whose **$800 in calls stayed $800** where a floor would have lifted it. So do not
expect a floor there, and do not read its absence as a defect.

Six agents filed this as a contradiction 13 times because the S23+ row read as unconditional.
The floor is real — one episode tops a cash solve to $1,000 *and* credits a prize solve $0 —
it is simply for CASH solves. This is also why `unnecessary house minimum` kept being flagged.

#### A SOLVE LIFTED TO THE HOUSE MINIMUM WILL NOT ADD UP — AND SHOULD NOT

When the recap says the solver took *"the house minimum"* or *"the $2K minimum"*, the
house paid a FLOOR rather than what the calls earned, so the round's money is
deliberately more than the sum of its calls. 1,044 rounds, every era S10-S44.

- **Transcribe the calls exactly as written and do NOT inflate any of them** to make the
  total reconcile. The gap is the top-up, and it is the correct answer.
- Put the recap's figure in `stated_totals` as always (PLURAL — the field is a list; two
  places in this file used to write `stated_total` and agents asked which was right), and say
  in the round `note` that the house minimum applied.
- *"unnecessary house minimum"* marks a round where **the floor WAS applied** — so the
  calls will NOT reconcile on their own, and the floor supplies the difference exactly as
  in any ordinary house-minimum round.
  **This line has now been wrong twice, in opposite directions.** It first said the phrase
  meant the solver had already beaten the floor; that was refuted. It was then corrected to
  "tells you NOTHING about the arithmetic", which was true of n=2 and became false at n=5:
  **every decidable case has calls BELOW the floor and standings rising by exactly the
  floor** (eps 149705, 166921, 128866, 148189, 150180 — five agents, five episodes). The
  positive rule is now available and this file was the last place still denying it.
  What remains genuinely unknown is why the recapper calls an applied floor "unnecessary" —
  his wording, not the money. No gate depends on that.
- **Not to be confused with** *"Consonants were worth the $1,300 minimum"*, which sets the
  speed-up RATE, belongs in `speed_up_rate`, and is not a top-up at all.

Gates G7 and G8 go n/a on these rounds automatically, so a shortfall here costs nothing.
Inventing value to close the gap, on the other hand, corrupts every call you touch.


#### `$N (letters left behind)` IS NOT A CALL — DO NOT EMIT ONE

**The single most dangerous look-alike in the prose.** A round often closes with the
solver's total and then names the letters *nobody ever called*:

> he scored **$5,950 (two P's and two Y's left behind, though)** — PR
> SHELF LIFE OF THE PARTY for **$4,350 (three F's left behind, though)**
> this guy wins another **$1,950 (two Y's left behind)**

That is the exact `$N (count X's)` shape the rule above prices PER LETTER — so applying
the rule literally emits a **P call worth $5,950**, for a letter the sentence says was
never called, at a figure that is the entire ROUND. 42 rounds carry one.

**The tell is inside the parentheses, not the shape: `left behind`, `left on the board`,
`never called`, `left up`, `unrevealed`.** When you see one:

- emit **no call** for those letters — they are the letters the solver *skipped* by
  solving early, and they are still blank on the final board;
- the figure is the solver's **round total**, which is exactly what `stated_totals` is for;
- if the same letter genuinely WAS called earlier in the round, that earlier call stands
  on its own token — this aside never adds one.

Gate **G11** fails any round that calls a letter the prose states was left behind, so
this is checked rather than trusted.


### Two more forms, and what `leading` actually means

- **`on $N` after the letter** (`no L on $3,500`, `D for dud on $10K`) is the wheel
  space landed on, same meaning as the parenthetical: `value_form: "trailing"`.
- **A parenthetical in a SPEED-UP is usually a RUNNING TOTAL**, not that call's value
  (`Olga: Two N's ($3K)` then `Olga: Two T's ($6K)`). Tag it
  `value_form: "running_total"`. Do not put it in the `trailing` bucket — it would
  pollute the miss-rate statistics RULE 1 depends on.
- **`leading` is a TOTAL; `trailing` is PER LETTER. They are opposite.**
  `$1,100 T pair` (leading) means $1,100 for the pair. `3 S's ($600)` (trailing) means
  $600 EACH, i.e. $1,800.

- **THE NAMES ARE SEMANTIC, NOT POSITIONAL, and the COUNT-FIRST form is the trap.**
  `three $5K C's` puts the figure before the letter, so it LOOKS leading and is easily
  mis-sorted. It is **PER LETTER**: `trailing`.

  The proof is the wheel itself. Across the 23 measured instances, the total reading
  implies spaces of $233, $267, $167, $833, $1,667 and the like, while the per-letter
  reading gives a value that era's wheel documentedly carried every single time —
  **23 of 23 against 1 of 23**, checked against `math/data/shared/wheel_spaces.json`.

  So sort by MEANING, and when the form is ambiguous, ask which reading gives a real
  wheel value:

  | prose | means | `value_form` |
  |---|---|---|
  | `$1,100 T pair` | $1,100 for the pair | `leading` |
  | `T for $900` | $900 for the call | `earned` |
  | `3 S's ($600)` | $600 each | `trailing` |
  | **`three $5K C's`** | **$5,000 EACH** | **`trailing`** |
  | **`T×3 ($1,500)`** | **$1,500 for the THREE** | **`leading`** |

  The count-first form runs to **4,180 occurrences corpus-wide**, about one in seven
  value-bearing calls and concentrated in S21-S44, so mis-sorting it would put the
  money wrong by a factor of `count` on every one of them.

  **THE `LETTER×count (figure)` SHAPE IS A TOTAL, AND IT IS THE ONE THIS TABLE USED TO GET
  BACKWARDS** (added 2026-10-01). Written `R×1 ($700)`, `T×3 ($1,500)`, `N×4 ($2,800)`, it
  looks like the letter-then-parenthesised-figure forms above and would be read per letter —
  which is wrong by a factor of `count`. It is **186 calls and S43 ONLY**, a single season's
  house style, so it is rare but concentrated: an S43 episode using it will have several.

  Three extraction agents reported this independently on different days, each from exact
  closes, and the space oracle settles it without taking their word: `T×3 ($1,500)` divides
  to **$500**, a real S43 space, while $1,500 per letter is **not a space in any S43 era**.
  For `count = 1` the two readings coincide and nothing turns on it.

  **Do not confuse it with `3 S's ($600)`**, which is COUNT-first and per letter (1,343
  occurrences, S10-S43). The discriminator is which side of the letter the count sits on:
  count before the letter means per letter, `×count` after it means total.

  **Transcribe the stated figure either way — never multiply at extraction.** But
  downstream MUST apply the right convention per `value_form`, or money is wrong by a
  factor of `count`. This is why `value_form` is recorded at all.

### `floor_topup` — the HOUSE-MINIMUM TOP-UP, when the recap writes the top-up not the floor

A sub-floor solve is lifted to the era's house minimum, and the recapper usually says so with
the word "minimum". **Often he writes only the TOP-UP instead:** `she wins a $400 bonus`,
`a $300 remainder`, `solves for a $100 bonus`. Eight extraction shards reported this
independently on 2026-10-01, every one summing to exactly $1,000 against sub-floor calls.

**When the recap states a top-up figure rather than a floor, put the TOP-UP in
`floor_topup` on the ROUND** — a plain number, the amount added, not the floor reached:

```json
{"label": "Round 1", "floor_topup": 400, "calls": [...], "stated_totals": [...]}
```

- The figure is the **DELTA**. `a $400 bonus` on $600 of calls is `floor_topup: 400`, and the
  floor it reaches is $1,000. Recording 1000 there is wrong.
- **Only when the recap states it.** If the prose says "house minimum" or "$2K minimum",
  leave `floor_topup` out — the existing wording is already read.
- **It is CHECKED, not trusted.** The validator requires `priced calls + floor_topup` to
  equal the era floor; if it does not, the field is REFUSED and the round reconciles
  normally. So a mistaken figure makes the round fail rather than excusing it, and you lose
  nothing by recording an honest reading.

**WHY A FIELD AND NOT A PATTERN, since this file otherwise prefers transcription.** The
arithmetic alone cannot settle it: calls of $600 against a stated $1,000 is EITHER a floor
lift OR a missing $400 call, and nothing but the prose distinguishes them. And a pattern
cannot read it safely either — the validator's `_FLOOR_STATED` returns the figure it captures
AS the floor, so merely teaching it the word `bonus` would make a `$50 bonus` round's floor
$50. You are reading the sentence; record what it says and let the arithmetic confirm it.

### `flip` — did the contestant FLIP the Mystery Wedge, and what happened?

**This is the one field whose absence makes a settled value unusable.** The Mystery Wedge's
value is known — face $500/letter before S22 and $1,000 from S22, or a FLIP — but nothing in
the call schema said whether a flip HAPPENED, so a winning flip and a declined face are
indistinguishable downstream and `wedge_cash` refuses to price either. A settled VALUE is not
an ATTRIBUTABLE one.

On the CALL that landed on the wedge:

```json
{"player": "Lee", "letter": "S", "count": 3, "outcome": "hit",
 "wedge": "MW", "flip": "won"}
```

`flip` is exactly one of:

| value | meaning |
|---|---|
| `"declined"` | kept the face value — the common case, and what an unmarked MW hit used to be assumed to be |
| `"won"` | flipped and the reverse was the prize |
| `"lost"` | flipped and the reverse was BANKRUPT. **The lettered call KEEPS `outcome: "hit"` and a SEPARATE `bankrupt` entry follows it**, per RULE 1's two-entry ruling — which this row used to contradict, as two shards pointed out. `flip: "lost"` goes on the LETTERED call, the one that landed on the wedge. Merging them would delete a hit that the final board shows lit |
| `null` | the prose does not say. **Use this freely; it is the honest answer and it is not a defect.** |

**WHAT A WON FLIP PAYS IS ERA-DEPENDENT, so do NOT fill in a figure.** Published: the Mystery
Round debuted 2002-09-02 (S20) and *"the prize was often in the $10,000 RANGE ... frequently a
compact car such as a Chevrolet Aveo, or $10,000 in credit to a merchant"*; from **2005-10-03**
— the start of S23 — *"it has almost always been"* **$10,000 cash**. So before S23 a won flip is
a PRIZE, not cash, and three shard observations bear that out: a $14,070 Honda Civic DX at S20,
a $10,000 amazon.com spree at S21, and a $13,210 Toyota Yaris at S24 — the last one inside the
"almost always" exception.

**RECORD PRIZES ON THE ROUND, as a LIST:
`prizes: [{"item": ..., "figure": ..., "player": ..., "state": ...}]`**
(`figure: null` when the page states no worth; `player` when it is clear whose it was).

**`state` IS REQUIRED AND HAS FIVE VALUES**, because "a prize was in this round" and "a player
banked a prize" are different facts and the money depends on which. One shard enumerated all
five from its own thirteen episodes and noted that today they are *"all five indistinguishable
downstream"*:

| `state` | what happened | does the worth count? |
|---|---|---|
| `won` | landed on it, letter HIT, and kept the round | YES — it is in that player's total |
| `forfeited` | won it, then lost the round to another player | NO, and it is nobody's |
| `bankrupted` | won it, then lost it to a Bankrupt | NO |
| `missed` | landed on it and the letter MISSED, so it was never collected | NO |
| `offered` | announced on the wheel and never landed on at all | NO |

**AN `offered` PRIZE OFTEN BELONGS TO THE EPISODE RATHER THAN TO ANY ROUND, and `prizes` is
round-level — so say which round you attached it to and why.** A shard found both halves of
this. Two prizes were announced between the `$2K Tossup` and `Round 1` with no round attached
at all. Worse, the announcement position is a WEAK signal in the early era: in another episode
the BEAUTY card is announced after Round 1 and is actually landed on **two rounds later**, in
the Jackpot Round, because **an unwon prize wedge stays on the wheel**. So an `offered` row
keyed to where it was announced can be right about the episode and wrong about the round.

**THE RULE, now that two shards have placed these differently and both said so:**

1. **A prize that was LANDED ON belongs to the round where the LANDING happened**, never to the
   round whose announcement preceded it. One episode announces a trip and a gift tag before the
   Jackpot Round and both are landed on in *later* rounds; another announces a prize after Round
   1 and it is landed on two rounds later, **because an unwon prize wedge stays on the wheel.**
2. **A prize never landed on (`offered`) has no landing round**, so attach it to the round the
   announcement precedes, and say in that round's `note` that the attachment is positional.
3. **An `offered` row never implies the prize was in play in that round**, and nothing downstream
   may read it that way.

An episode-level home for an offer would be better than rule 2 and does not exist yet; until it
does, rule 2 at least makes two shards agree.

**THIS IS A RULING, NOT A SUGGESTION.** Four shards raised it independently, one adopted
exactly this convention unprompted and said plainly that *"other shards will pick differently
unless the spec rules on it"* — so the spec is ruling. The failure it prevents is concrete: a
`figure` recorded on a `missed` landing **invites crediting money nobody won**, which one shard
found four times in thirteen episodes. Note `offered` matters more than it looks — two shards
reported gift tags and a Ford Ranger that were *announced and never landed on*, and a reader
who treats an `offered` row as money will credit a prize that was never in play.

**A WON FLIP FROM S23 ON IS CASH, NOT A PRIZE — DO NOT PUT IT IN `prizes`.** A shard flagged
that it recorded `prize_figure: 10000` for an S27 *"the $10K's there!"* and that a money path
pricing `flip: "won"` at $10,000 **and** reading the prize worth would **double-count**. So:
`flip: "won"` carries the $10,000 by itself from S23; `prizes` is for the pre-S23 era where a
won flip paid an actual prize (a car, a shopping spree), and there the worth is load-bearing.

**IT IS A LIST BECAUSE ONE ROUND CAN HOLD TWO PRIZES THAT BOTH MATTER**, which a shard hit three
times in fifty wheel rounds: a Vegas trip worth $5,800 lost to a Bankrupt *and* a $5,400
ST. MAARTEN won in the same round; a $8,575 SURPRISE cruise *and* a $4,965 Spain trip on one
player's calls, where the page's own `$27,490 cash & trips` needs both; and a gift tag beside a
Prize Puzzle trip. A singular pair forced one of each pair into a free-text note.

**That instruction was WRONG as first written and FIVE of six shards caught it.** It said to use
`prize_item`/`prize_figure` "as you would any other" — and those fields existed ONLY on the
bonus-round schema, so there was nowhere on a wheel round to put them. Shards variously put
them on the call, on the round, or in a free-text note and flagged that they had invented the
placement, which is exactly the right behaviour. **The ROUND is now the sanctioned home.**

**And it is not only for flips.** The same hole affects every prize wedge, gift tag and ½-car
plate, whose stated worths are routinely REQUIRED to reconcile a `lost`, `at_risk` or `solve`
figure — one shard listed three such figures ($4,480, $10,999, $28,450) that cannot be checked
without them. A worth you leave out is money the dataset cannot recover.

### `category_bonus` — the SECOND question some rounds carry

**REDESIGNED 2026-10-02 after two shards faulted the first version for four different reasons.**
It was a single object `{player, amount, won}` on a round whose category was one of eight named
ones, and the spec claimed the bonus always sits OUTSIDE the round's arithmetic. All of that was
too narrow. What the pages actually show:

```json
"category_bonus": {
  "question": "name the year",
  "folded_into_round_figure": false,
  "attempts": [
    {"player": "Eirik", "said": "1997", "won": false},
    {"player": "Michele", "said": "1999", "won": false},
    {"player": "Mark", "said": "1996", "won": true, "amount": 1000}
  ]
}
```

- **`attempts` IS A LIST — for TWO reasons, and a shard found the second one.** Several
  contestants can try in turn, which is what the list was designed for; but it is also ONE
  contestant guessing repeatedly, which the original rationale would not have predicted. A shard
  met five attempts by a single player (Pluto, *"The moon?"*, Mars, Saturn, Mercury) and noted
  the stated reason *"would not have predicted it"*. Both shapes use the same list. Two instances, both at
  three attempts: an S13 `CLUE` round where the solver and a second player missed the year and a
  **third** player took it, and an S10 `CLUE` round where all three failed. The old single object
  forced a choice between recording the winner and discarding two negative controls, or recording
  a miss and discarding the payout.
- **THE BONUS'S STAKE AND WHETHER IT PAID ARE SEPARATE FACTS — `stake` ON THE BONUS,
  `paid` ON THE ATTEMPT.** `amount` used to be defined as winning-attempt-only, and **three
  shards filed the same gap**: a bonus whose value the prose STATES but whose attempt FAILED had
  nowhere to put the figure — *"She flubbed the $3K bonus answer"*, *"the $2K bonus"* on a failed
  attempt. One shard measured the cost: across four bonus rounds the field captured the value
  **once**. So write `"stake": 3000` on the `category_bonus` object (what it was worth, however
  it ended), and `"paid": true/false` on the attempt.
- **`correct` AND `paid` ARE ALSO SEPARATE, because an answer can be RIGHT and earn NOTHING.**
  A shard hit it squarely: after five guesses a contestant says `Mercury`, which is right, and
  Pat's reply is *"Yes! She doesn't get anything for that!"*. Under a single `won` flag, `true`
  asserts a payout that did not happen and `false` denies a right answer — so that shard
  recorded `false` (money being what downstream consumes), flagged the gap, and said correctly
  that this is **a fourth state, not a variant of the three**. `paid: true` with
  `correct: false` should not occur; if a page shows it, flag it rather than smoothing it.
- **AN ATTEMPT WHERE NOTHING WAS SAID TAKES `said: null` AND `blank: true`.** A shard met
  *"blanked on MAD HATTER"* -- asked, and gave no answer -- and pointed out that `said: null,
  correct: false` is **indistinguishable from a wrong guess the page did not quote**. For a
  corpus about guessing behaviour those are different events, and the buzz schema already
  draws the same line with `timeout`. So mark the blank.

### `blank: true` APPLIES EVERYWHERE A PLAYER CAN BE ASKED AND SAY NOTHING

**Extended 2026-10-03, the user's decision, after census1 shards hit the same wall twice
more.** `said: null` means *"we cannot recover what was said"*, so without a separate flag a
player who **produced no answer** is byte-identical to one whose wrong guess the page simply
did not quote. Those are different events, and the difference is the whole point of a corpus
about guessing. So `blank: true` is valid on **all three**:

| where | the case that forced it |
|---|---|
| `category_bonus` attempt | *"blanked on MAD HATTER"* — the original |
| **`bonus` round** | *"STILL BLANKS OUT"* — asked, gave nothing. A shard borrowed `blank` here and **correctly flagged the placement as its own invention**; it is now sanctioned. |
| **a `buzz`** | the clock beat a **PARTIAL** answer, so `timeout` forces `said: null` and DELETES the partial, while `wrong_buzz` asserts a wrong guess that was never made. Record the partial in `said` and set `blank: false`; use `blank: true` only when nothing at all was produced. |

- **It is BACKWARDS-COMPATIBLE: omitting `blank` still means "unknown"**, which is exactly
  what every round extracted before this change meant. Nothing needs re-reading.
- **`blank: true` with a non-null `said` is a contradiction** — if a string was recorded,
  something was said. Flag it rather than emitting it.
- **Do NOT use it for a player who never acted at all.** A contestant who did not buzz is
  not a blank; emit no event. The distinction is whether they were ON the hook: asked and
  silent is a `blank`, never asked is nothing.
- **`correct: true, paid: false` HAS TWO DIFFERENT CAUSES AND BOTH ARE REAL.** The example
  above is a host RULING. A shard found the other: *"she said the right one of San Diego too
  late"* -- a `WHERE ARE WE?` round where the answer was right and the CLOCK beat it, pinned
  by standings leaving no room for the payout. That is the first page-sourced instance of the
  fourth state outside the spec's own example, and it arrived by a mechanism the example does
  not mention. Record the cause in the attempt's note; never fold it into `correct: false`.
- **`amount` goes on the PAID attempt only** — what was actually handed over, transcribed,
  `null` if unstated. It is usually equal to `stake`; where they differ, both are real.
- **IT IS NOT CATEGORY-BOUND.** An S10 round with category `PLACE` carries *"a $1K surprise
  bonus question on what's the capital of that state…and she's right w/ Austin"*. The eight
  categories in the old list are where it is COMMON, not where it is possible — so judge from
  the prose, never from the category, and `question` records what was actually asked.
- **`folded_into_round_figure` EXISTS BECAUSE THE OLD SPEC WAS WRONG.** It said *"every round
  observed with one reconciles EXACTLY WITHOUT the bonus; it appears only in the standings"*.
  An S16 episode refutes that in two rounds at once: calls of $2,500 against a stated
  `"his total for that round was $5,500"` and $1,900 against `"for $3,900 in that round alone"`
  — short by exactly $3,000 and $2,000 — with the standings confirming both stated figures and
  the episode's other four closes exact. So set the flag TRUE when the round's own figure
  already contains the bonus, and in that case **do** put the figure in `stated_totals` as
  written; set it FALSE (the common case) when the bonus appears only in the standings, and keep
  it out.
- **THERE ARE THREE STATES, NOT TWO, AND THE THIRD IS THE COMMONEST.** Two shards independently
  reported that the first version could not express it:
  - **asked and won** — an attempt with `correct: true, paid: true`;
  - **asked and missed** — an attempt with `correct: false`. Only use this when the prose actually
    narrates an attempt;
  - **the category carries a bonus, the source says NOTHING, and the standings prove none was
    paid.** Record `"category_bonus": {"asked": false}` with no `attempts`. Do NOT use
    `correct: false` for it — that asserts an attempt the page never states. This is the shape of
    two of three bonus-category rounds in one shard, and the standings evidence is often sharp:
    a round closing exactly with the solver's standings equal to the round figure proves no
    bonus was paid.
  The recapper naming the source HIMSELF — *"She recited … from The Wizard of Oz"* — is not a
  contestant answering, so it is not an attempt either.

**The value is an ERA SERIES and it is wider than first recorded**: $500 at S10-S11, **$1,000
also seen at S10**, $500 in S13 through 1995-12-08 and $1,000 from 1995-12-13 (a category heading that names its stake, like `$1K SLOGAN`, pays that stake regardless), $2,000 at S14 through early S17 (to about 1999-09-29), $3,000 from October 1999 through S28 (`check.py category-bonus-era`, 2026-10-14: every paid S14-S16 bonus is $2,000, 36 printed). Transcribe a printed amount. **Since 2026-10-11 an
unprinted one may be WORKED OUT** when the round's figures force it (the solver's standings
rise, or a figure that includes it) — record `"amount_source": "derived"` and a `"derivation"`
on the attempt; the validator labels the round `derived`, never confirmed. This replaces the
old "never infer from a standings delta" (the user's decision: a labelled worked-out value
beats a blank).

**THE `PUZZLER` IS A DIFFERENT THING AND DOES NOT BELONG HERE.** It is a whole second PUZZLE
with its own category, answer and board — the task file's `known_answers` carries it — not a
question with an answer.

**BUT THEY CAN BE THE SAME EVENT, AND REMOVING `PUZZLER` FROM THE CATEGORY LIST DID NOT CLOSE
THAT.** A shard found a `QUOTATION` round whose category bonus IS "name the source" — asked,
on a board, as a Puzzler. Both readings pay $3,000 at S16, so **no arithmetic downstream can
catch a wrong choice**, which is the exact hazard the category-list removal was meant to end.

**THE TEST IS STRUCTURAL, NOT SEMANTIC: does the thing have its OWN CATEGORY AND ITS OWN
ANSWER STRING?** A Puzzler does — a second puzzle with a second board. A category bonus is a
question ABOUT the round just solved and has no category of its own. Where a page genuinely
does both at once, record `second_puzzle` (a board is the stronger evidence) and note in the
round that the same event would also read as a category bonus. **Never record both** — that
pays $3,000 twice.

**IT NEEDS A HOME WHETHER OR NOT THE PAGE HEADS IT, so record it as `second_puzzle` on the
round:**

```json
"second_puzzle": {"category": "THINGS", "answer": "ICE RINK", "board": "I _ _ / R I _ _",
                  "player": "Andi", "was_solver": true,
                  "won": true, "stake": 3000, "amount": 3000}
```

**`stake` IS SEPARATE FROM `amount`, FOR THE REASON `category_bonus` NEEDED THE SAME SPLIT.**
A shard met the Puzzler's DEBUT at S15 — *"She had a chance to win **$2K** more by solving this
PERSON… She blanked out on BRIDESMAID"* — where the page STATES the stake and the attempt
FAILED, so `amount` (what was handed over) is `null` and a stated figure had nowhere to go. That
is the identical hole three shards filed against `category_bonus.amount`; it is fixed here the
same way. `stake` is what it was worth however it ended; `amount` is what was paid.

**`was_solver` exists because `player` alone cannot say it.** RULES.md records a *category*
bonus answered by a NON-solver twice (S11 and S13). Both Puzzlers measured so far went to the
solver, but if one ever does not, the distinction is load-bearing and unrecoverable afterwards.

**IT ALSO TAKES AN `attempts` LIST, THE SAME SHAPE `category_bonus` HAS, AND TWO SHARDS ASKED
FOR IT INDEPENDENTLY.** One Puzzler has a wrong guess AND an adjudication **reversed on air**:
the contestant said `LOLLIPOP`, then `LOLLIPOPS`; the producers first ruled it out — *"it's only
one guess a puzzle, and that LOLLIPOP w/o the S before the correct answer is not acceptable"* —
and after the break Pat ruled the rulebook does not prohibit multiple guesses and the $3,000 was
credited. A bare `won: true` is right about the money and **silently discards both the wrong
guess and the fact that the ruling changed.**

```json
"second_puzzle": {"category": "THINGS", "answer": "LOLLIPOPS", "board": "____IP_P_",
                  "player": "Andy", "was_solver": true, "stake": 3000, "amount": 3000,
                  "attempts": [{"said": "LOLLIPOP", "correct": false, "paid": false},
                               {"said": "LOLLIPOPS", "correct": true, "paid": true}]}
```

Use `attempts` whenever the page quotes what was said; keep `won` for the outcome of the whole
thing. Where an on-air ruling was reversed, say so in the round `note` — there is no field for a
rulebook argument and there should not be.

This used to say "record it as its own round when the page gives it a heading" — and a shard
found that **neither of its two Puzzlers was headed**. Both are introduced mid-paragraph
(*"To nearly double that money, here's THINGS…"*), so there was no home at all, and in one of
them the Puzzler **was won and paid $3,000** — a real payout lost rather than just a board.
**THE PAYOUT IS A FLAT $3,000, AND THREE SHARDS PINNED IT INDEPENDENTLY.** It is not a
doubling, which the "nearly double their money" phrasing invites:

- one episode's solver banks a stated $1,600, the next standings read $4,600, and nothing else
  was earned — **$3,000 exactly**, where a doubling would have paid $3,200;
- another closes to the dollar at a stated $3,400 with next standings of $6,400 — again
  **$3,000**, and the same *"to nearly double his money"* wording;
- a third round's own figure happened to BE $3,000, so a doubling and a flat $3,000 predict the
  same $6,000 — which is why the first two cases are the ones that decide it.

**And there is a clean negative control:** a fourth episode's Puzzler was MISSED, and that
player's standings are exactly their two solve figures with nothing added.

$3,000 is also RULES.md's S16-S23 figure, so the corpus and the era table agree. A printed
amount is TRANSCRIBED; an unprinted one that the round's figures force may be WORKED OUT, with
`"amount_source": "derived"` and a `"derivation"` (2026-10-11, see "WORKED-OUT VALUES").

### HOW FAR TO TRUST A PRINTED BOARD — measured, and it depends on the ROUND TYPE

All six shards of the 2026-10-02 run filed a board defect of the same shape: **the board lights
one occurrence of a letter and blanks another**, which a physical board cannot do, since
revealing a letter reveals every cell of it at once. Counted over every round carrying two or
more boards:

| round type | rounds | boards with an impossible reveal | |
|---|---|---|---|
| **`toss_up`** | 2,888 | **1,118 — 38.7%** | **EXPECTED, NOT A DEFECT** |
| `wheel` | 1,868 | 38 — 2.0% | a real transcription slip |
| `speed_up` | 2,382 | 17 — 0.7% | " |
| `bonus` | 5,819 | 1 — 0.0% | " |

**A TOSS-UP BOARD REVEALS INDIVIDUAL CELLS IN RANDOM ORDER, not every occurrence of a letter at
once.** So the same letter lit in one word and blank in another is normal there and must never
be filed as a defect. One shard filed exactly that, then checked five more toss-up boards,
found the same pattern in every one with cell counts matching the answers, and **retracted its
own claim** — which is the right sequence and is why this is written down.

**On a wheel, speed-up or bonus round the board is trustworthy 98–100% of the time**, so an
impossible reveal there IS worth a `source_defect`. Thirteen of the sixteen such rounds in the
trial still PASSED G1 and none failed, because the extractors transcribed the answer-consistent
reading and noted the defect — so this is the system working, not a gap.

**For anyone building a board check: exclude `toss_up` or it will convict 1,118 correct
rounds.** G1 is already safe, because a toss-up carries no `calls` and goes n/a.

### `stated_totals` — transcribe the recap's own arithmetic so it can check yours

The recaps constantly state what a round was worth: `solve for $14,450`, `lost
$3,800`, `she banks $4,700`. **Record those figures**, on the round:

```json
"stated_totals": [{"player": "Kiesha", "amount": 14450, "kind": "solve"}]
```

`kind` is one of:

| kind | meaning |
|---|---|
| `solve` | what the SOLVER banked — the only money anybody keeps from a round |
| `lost` | what a **Bankrupt** took, immediately and irreversibly |
| `at_risk` | round money that existed and was **FORFEITED** because somebody else solved, e.g. `($16,850 at risk)`. Not money anyone kept |
| `checkpoint` | a **PARTIAL** running total quoted mid-round — `Current Bank: $2,300` — covering only the calls SO FAR, whatever happened afterwards |
| `round` | any other round figure the recap states and none of the above fits |
| `jackpot_pot` | a WON Jackpot pot the recap states SEPARATELY from the solve figure — real money the player kept, which used to be dropped. Not for an `UNCLAIMED`/`STOPPED AT` pot, which has no owner |

**`checkpoint` EXISTS BECAUSE `at_risk` WAS SELF-CONTRADICTORY FOR ONE REAL CASE, and two
agents hit it independently.** `Current Bank: $2,300` is quoted as a player boards the Express
and she then SOLVES and keeps it. By `at_risk`'s first clause it qualifies (a running total
quoted while the round is live); by its second it does not (she kept it). It is not `solve`
either — the solve figure is the round's full total, $9,300, not the mid-round $2,300.

So the distinguishing property is not timing or wording, it is **partiality**: a `checkpoint`
reconciles only against the calls UP TO THAT POINT, never the whole round. Both agents filed
`at_risk` and both warned that a validator comparing it to the full call list would report a
defect that is not one — they were right, which is why **G7 skips `checkpoint` entirely**.

Use `at_risk` when the money was forfeited, `checkpoint` when the figure is simply a partial
tally. If a mid-round figure is later forfeited, file the forfeit as `at_risk` on its own; do
not overload one entry with both meanings.

**`at_risk` is about the QUANTITY, not the wording or the timing.** The recaps describe
the same thing several ways — a live parenthetical (`($16,850 at risk)`), a loss to a dud
(`to throw away $7,150`), a post-solve tally (`left behind in the other banks`). All are
`at_risk`: round money that existed and was forfeited because somebody else solved. Only
a **Bankrupt** takes `lost`. Three agents independently filed all three wordings as
`at_risk` and each asked for this ruling, so it is now stated rather than inferred.

**Use `at_risk`, not `round`, for an "at risk" figure.** Nothing in a round is banked
until someone solves it (see RULES.md), so a contestant who builds a total and then
merely MISSES loses all of it once another player solves — cash and prizes together.
Those quoted totals are therefore a *risk* measurement, which is exactly what the
strategy analysis needs, and folding them in with banked money would make both
meaningless. Agents used `round` for both before this was written. Transcribe the number AS WRITTEN — this is RULE 2, not arithmetic. You are
not being asked to reconcile anything; the validator does that, and it is the only
check on the money at all.

**Why this is worth the extra field.** G1 through G6 check letters, boards, turn
structure and counts. NONE of them looks at money, and two convention errors got into
the spec anyway — the count-first form read as a total when it is per letter (4,180
calls), and a Free Play vowel charged $250 it never cost. Both were found only because
an agent reconciled a round by hand and mentioned it in a note. Recording the figure
turns that lucky catch into a gate.

**Only money somebody actually HELD goes in `stated_totals`.** Two shapes recur and
neither belongs there, because the validator will try to reconcile them against the calls
and report a defect that is not one:

- **A counterfactual** — "could've had $11,250 *had she hopped on*". Nobody held it.
- **A pot, not a player's money** — `UNCLAIMED JACKPOT: $9,550`, `JACKPOT STOPPED AT:
  $10,900`. An unclaimed pot has no owner, so it never goes in `stated_totals`.
- **A WON pot is SEPARATE from the solve figure about three times in four, and the recapper's
  wording says which.** This bullet used to read *"a Jackpot a player DID win is already their
  `solve`"*, which two shards contradicted with standings arithmetic — and counting the
  notations corpus-wide settles it:

  | wording | n | what it means |
  |---|---|---|
  | `and a $7,750 pot`, `plus an $8,500 pot` | **112** | the pot is **NOT** in the figure |
  | `for $9,350 (including an $8,200 pot)` | 36 | the pot **IS** in the figure |

  So: when the pot is stated SEPARATELY, put the SOLVE figure in `stated_totals` as the round
  money and record the pot as its own entry with `kind: "jackpot_pot"` — it is real money the
  player kept and leaving it out loses it. When the wording says *including*, the figure already
  contains it and a second entry would double-count. **Both shards that hit this kept the pot
  out entirely so that G7 would still reconcile, and said so — the right instinct, but the money
  was then uncaptured.**

Put either in the round `note`; both are worth having, neither is a round total. (Agents
filed these under `round` with a `null` player and flagged them for a ruling — this is it.)

**When the round cannot be reconciled, that is fine and expected.** A prize, gift tag,
Jackpot, Wild Card or Top Dollar pays an amount the recap never writes, so a round
containing one is reported n/a rather than failed. Record `stated_totals` anyway —
knowing a round is unreconcilable is itself worth having — and never fill in a wedge's
cash to make the sum work. That would be inventing a number, which RULE 2 forbids.

## RULE 2 — `value` is transcription, not arithmetic

Record the figure the recap states for that call; `null` if none. Never compute one:
do not multiply a speed-up rate by a count, do not split a group total, do not infer a
wedge value. `near $X` locates a wedge on the wheel and is not that call's value.

### RULE 2b — `value_derived`: when the round's OWN ARITHMETIC forces the answer

RULE 2 stays exactly as above, and `value` remains transcription. But a figure the recap
never writes is sometimes **uniquely determined anyway**, and refusing to record it has been
costing real money: 119 rounds in the trials are blocked by a single unpriced wedge, and in
many of them the round states a total, every other call is priced, and the missing figure
follows by subtraction. You can see it; the pipeline throws it away.

So there is a second field. **It is NOT `value` and must never be put there.**

```json
{"letter": "C", "wedge": "TD", "value": null,
 "value_derived": 3500,
 "derivation": "stated solve $6,150; priced calls $650 R + 2x$500 S + $1,000 N = $2,650; vowels -$500; residual $3,500 over 1 C, a real S39 space"}
```

**`value_derived` IS THE TOTAL FOR THE CALL, never a per-letter rate.** It is the residual
itself: what that call contributed to the player's money, all occurrences together. So a
three-occurrence call at a $500 space carries `1500`, not `500`. (This is why it needs no
`value_form` — there is nothing to interpret, because you solved for it rather than
transcribing it.) **The first version of this section left that unstated and its own
example contradicted itself**, pairing `value_derived: 3500` with a derivation ending
`residual $3,750 over 1 C`; the first agent to use the field asked outright, used the
total, and was right.

**THE CONDITIONS. All of them, or leave it null:**

1. **The round states a figure you can reconcile against** — a `solve`, `lost` or `round`
   figure for that player. **NOT `at_risk` and NOT `checkpoint`.**
   An agent argued for admitting `at_risk`, reasonably: unlike a mid-round `checkpoint` it
   is money that existed and was forfeited when somebody else solved, so it looks like it
   should equal the calls. **Measured, admitting it moved rounds out of `exact` and into
   `unreconciled` in every trial**, with `not_checked` unchanged — so the EXCLUSION stands.

   **BUT THE STATED REASON FOR IT WAS WRONG, and six shards were right to keep filing against
   it (corrected 2026-10-02).** This paragraph used to say those figures are *"quoted at a
   moment, not summed over the round"*. Measured over every `at_risk` figure in the extracted
   corpus with a named player and fully priceable calls:

   | kind | an EXACT whole-run sum | not |
   |---|---|---|
   | **`at_risk`** | **167 (72.9%)** | 62 |
   | `checkpoint` | 7 (26%) | 20 |

   So `at_risk` IS summed over the round, most of the time; `checkpoint` genuinely is a moment,
   and condition 1 was right about it and wrong about the other. **And the misses have ONE
   cause, not a vague one** — a PRIZE WORTH folded into the figure, which is why the mismatches
   cluster at +$6,000, +$7,000, +$9,000 and +$10,000:

   | the round | `at_risk` is an exact whole-run sum |
   |---|---|
   | **holds no prize** | **106 of 115 — 92.2%** |
   | holds a prize | 61 of 114 — 53.5% |

   **The opening this leaves, and it is the user's call rather than an agent's.** A prize-free
   round's `at_risk` is reliable at 92.2%, so condition 1 could admit it there and recover real
   coverage. The reason it is NOT admitted yet: a RULE 2b derivation is marked
   `money_status: derived`, which reconciles BY CONSTRUCTION, so the residual ~8% would produce
   a wrong value that passes its own recompute. Whether 92.2% clears this project's bar for a
   number that can reach a published figure is a correctness-bar decision, not a measurement.
2. **Exactly ONE UNKNOWN remains — count unknowns, not calls.** Two unknowns and one
   equation is not a derivation, it is a guess with arithmetic attached, and it is the
   commonest way a wrong value gets adopted here. But note what that does and does not
   exclude:
   - **The same wedge hit TWICE in one round is ONE unknown.** Three Top Dollar letters
     across two calls give `3 x TD = residual`, which solves. Derive both calls.
   - **A call priced by a SETTLED RULE is not an unknown.** A round holding an Express run
     (a joined rule) plus one Top Dollar has one unknown, not two. **You must NAME the
     dependency in the derivation** — "Express landing priced at $1,000/consonant per the
     joined rule" — so that if the rule later moves, every derivation resting on it can be
     found. A derivation that leans on an UNSETTLED value is not a derivation; leave it.
3. **The result is admissible.** It must be a real cash space for that season, a documented
   flat wedge worth, **or the PLATE-ON-A-SPACE decomposition** — a documented plate worth
   plus `count x` a real space, which is the settled form for the gift tag and the ½-car
   plate. **`$10K` IS TWO MECHANICS AND ONLY ONE OF THEM IS A PLATE** (resolved 2026-10-01,
   nine observations splitting with no overlap): the ORIGINAL wedge, a bare `$10K` at or
   before S23, occupies its own slot on the wheel and pays **$10,000 FLAT with nothing
   added**, while a NAMED one (`$10K TEXAS`, `$10K TAMPA BAY`, S35 and S43) is a plate over
   an ordinary space and pays **$10,000 plus that space**. The discriminator is the sponsor
   name. Record the call's TOTAL in `value_derived` and spell the
   decomposition out in the derivation. A residual landing on none of these ($833/letter,
   say) means the round is contaminated, usually by a folded prize worth: leave it null.
4. **`derivation` is REQUIRED and must show the arithmetic**: the stated figure, the priced
   calls, the vowel charges, the residual and the count. A `value_derived` without a
   checkable derivation is rejected outright.
5. **SAY SO IF THE RESIDUAL EQUALS THE ERA'S HOUSE FLOOR.** A residual of exactly $1,000 at
   S23+ is ambiguous between a real wedge payment and a floor top-up, and the two are
   indistinguishable from the arithmetic alone. Derive it only when something else settles
   which it is — a prize taken (the floor does not reach a prize solve), or the prose
   naming the minimum — and put that reason in the derivation.

**SEVERAL PLAYERS MAY EACH HAVE A DERIVATION IN ONE ROUND.** The one-unknown rule is PER
PLAYER, because each player's figure is its own equation. A round where two contestants
each have one unpriced call and their own stated total yields two derivations, and that is
correct rather than a violation.

**IT IS RECORDED DIFFERENTLY, ON PURPOSE.** A derived round is reported `money_status:
derived`, never `exact` — because the round reconciles BY CONSTRUCTION once you have solved
for the missing term, so calling it independently verified would be circular. `derived`
ranks between `exact` and `not_checked`: better than unknown, weaker than checked.

**What the validator does with it:** recomputes your arithmetic. If its residual differs
from your `value_derived`, the round FAILS — so a sloppy derivation is caught, not trusted.

**Where this is worth reaching for**, from the wedges that actually block rounds today: Top
Dollar (18 rounds — it is the round's top cash space and varies by ROUND POSITION, so no
table can hold it and a per-round derivation is the only right answer), the gift tag, and
any wedge with no row in RULES.md at all. **Where it is NOT:** a speed-up rate, which is a
round-level field, and any round whose prose states the figure — transcribe that.

**A speed-up's per-consonant rate does NOT go on individual calls.** "Consonants were
worth $1,900 apiece" is a ROUND-level statement: put it in the round's
`speed_up_rate` field and leave each call's `value` null. One agent instead stamped
the rate onto every call as `trailing`, reasoning it is per-letter and transcribed
rather than computed — defensible, but it added ~18 guaranteed hits to the `trailing`
bucket, which is exactly the population RULE 1's miss-rate statistics are drawn from.
Round-level facts belong in round-level fields, and four agents have now asked for
somewhere to put this one.

**A MISSING `speed_up_rate` COSTS THE WHOLE ROUND'S MONEY, so find it — these are ALL the
phrasings.** Every call in a pure speed-up carries `value: null` by design, so the rate is
the ONLY thing pricing them; without it not one call in the round can be valued, and the
money for every player is lost. Measured: **37 of 642 trial rounds (5.8%) are unpriceable
for exactly this reason**, 148 consonant calls, and in the ones checked by hand the recap
states the rate outright and the extraction simply missed the wording.

| the recap writes | share of speed-ups | record |
|---|---|---|
| `consonants were worth $1,900 apiece` / `$1,900 each` | 34% | 1900 |
| `consonants … worth $1,900` | 16% | 1900 |
| `the $1,500 minimum` | 14% | 1500 — names the minimum CONSONANT value, bonus included |
| **`… has spun / spins / spun $1,600 per consonant`** | **9%** | **1600 — the form that was being MISSED.** ANY verb form of *spin*: `has spun` is 183 rounds and the PRESENT tense `spins` another 22, and an earlier version of this table listed only `has spun`, so those 22 stayed unpriced. Match on `per consonant`, not on the verb. |
| `$1,600's the last Final Spin of the week` | 1% | 1600 |
| `final spin` … `$1,600` | 5% | 1600 |
| **`$6K FS` / `$1,500 FS`** | — | **the RATE. `FS` HERE MEANS FINAL SPIN, NOT FREE SPIN.** |

**THE `FS` COLLISION, and it costs a whole round each time.** `"FS"` is also this spec's
wedge/token code for the **Free Spin** (see the `wedge` and `token_used` lists), so `$1,500 FS`
can be recorded as a wedge landing instead of the speed-up rate — and with no rate, every call
in a pure speed-up is `value: null` by design, so the entire round's money is lost. Disambiguate
by POSITION: a cash figure immediately before `FS`, in a speed-up, is the RATE; a bare `FS`
beside a letter call is the wedge. Two independent exact closes from one census1 shard:
ep22023 (S34) `$6K FS` closes at 3 × $6,000 = $18,000, and ep483 (S29) `$1,500 FS` at
4 × $1,500 = $6,000.

Two rounds confirm the missed form exactly: ep160876 (S42) `has spun $1,600 per consonant`
with four scoring consonants solves for $6,400, and ep146386 (S41) likewise — 4 x $1,600,
to the dollar, with the vowels free.

**If the rate genuinely is not stated, say so in the round `note` and leave
`speed_up_rate` null** — do NOT derive it from the landed spin by adding $1,000 yourself.
That is a rule, not a transcription, and RULES.md applies it downstream.

#### A MISS ABOARD THE EXPRESS IS A `bankrupt` **AS WELL AS** A `miss` — TWO ENTRIES

Landing on Express and choosing to play pays $1,000 per consonant — but a wrong letter while
aboard **BANKRUPTS** the player rather than merely ending the turn. The recapper says so:
*"one G on EXPRESS but SURPRISINGLY DECLINES, C for CRITICAL DUD (that would've resulted in
a BANKRUPT had he went on)"*.

**RECORD TWO ENTRIES: the `miss` as called, then a separate `bankrupt` with `letter: null`.**
A lone `miss` leaves the Express run's money standing and overstates the player by the whole
run — but a lone `bankrupt` DELETES A REAL MISS, and misses are the headline metric this corpus
exists to measure. Two entries are the only form that keeps both facts.

**THIS SECTION USED TO SAY `bankrupt`, NOT `miss` — ONE entry — AND THAT CONTRADICTED RULE 4**,
which has always said to *"record `bankrupt` after the miss only when the run was already
underway"*. A shard found the contradiction, chose two entries, and gave the right reason:
deleting a miss is the costliest error this spec names. **RULE 4 wins, and it is now the only
statement.** It is also the same shape as the `flip: "lost"` ruling — a lettered call plus a
separate bankrupt — which five shards have now validated with no friction.

**RULE 4's other half still holds: a wrong letter on the LANDING CALL ITSELF is an ordinary
miss with no bankrupt**, because the contestant never chose to play the run.

**`CRITICAL DUD` on its own does NOT mean this.** It is the recapper's phrase for any dud
with a lot on the table, and 529 rounds carry one with no Express involved. Only a dud
explicitly ON the Express (`CRITICAL DUD of P on EXPRESS`) is the bankrupting kind. If the
prose leaves it ambiguous whether the player was still aboard, say so in the round `note`.

#### THE SAME LETTER (`SL`) BONUS — RECORD IT AS `sl_bonus` ON THE CALL

A SAME LETTER round pays a flat **$1,000** on top of the ordinary spin value, **from S32
onward**. Before S32 SAME LETTER is a category with NO bonus (RULES.md has the evidence: 41
measured pre-S32 rounds need no bonus and none needs one; the recapper names the category's
S28 debut himself).

**Put `sl_bonus: 1000` on the SL call when the bonus is NOT already inside the figure you
transcribed, and `sl_bonus: 0` when it is.** You are the only one who can tell, because there
are THREE notations and `value_form` can only see two of them:

| the page writes | `value` / `value_form` | `sl_bonus` |
|---|---|---|
| `the SL Bonus of five C's for $5K` | 5000, `leading` (the total) | **0** — already in |
| `the SL bonus of three $700 B's` | 700, `trailing` (per letter) | **1000** |
| `SL of three B's for $1,800 + $1K` | 1800, `leading` | **1000** — stated beside it |

**The third form is the whole reason this is a field.** A letters-only total looks identical to
a bonus-inclusive one, so nothing downstream can distinguish them from the numbers; only the
`+ $1K` wording does, and three rounds in the corpus use it. **ON A PRE-S32 SAME LETTER ROUND, WRITE `sl_bonus: 0` — DO NOT OMIT IT.** Omit the field
only on a round that is not SAME LETTER at all.

**TWO INDEPENDENT REASONS, one from a shard and one from the machinery.** A shard pointed out
that an omitted field is **indistinguishable from an extractor that never considered it**: a
correct pre-S32 extraction and a negligent one were byte-identical, which is intolerable for
a field this new. And the coverage report could not see the pre-S32 half of the rule AT ALL,
because its carrier predicate looked for `sl_bonus` and its competing reading worked by
STRIPPING it — on a round that omits the field, the first finds nothing and the second is a
no-op. So two exact discriminating closes at S29 and S30 counted for nothing, and
`same_letter` read UNTESTED while the evidence existed.

A `0` says "I applied the S32 boundary and assert no bonus here", which is a claim that can
be checked. An absence says nothing.

**THAT LAST CLAUSE IS DOING REAL WORK, AND A SHARD PROVED IT.** An S33 BEFORE & AFTER round
carries the aside *"(too bad this doesn't give her the SL Bonus)"* — a COUNTERFACTUAL about a
bonus that did NOT apply. Anything pattern-matching the string `SL Bonus` would have stamped
`sl_bonus: 1000` onto that call and inflated the round by $1,000; it closes exactly without one.
Judge from whether the round IS a SAME LETTER round, never from the phrase appearing.

#### A SOLVE FIGURE SPANNING A WHEEL FRAGMENT AND ITS SPEED-UP CONTINUATION

One puzzle, two page headings (`Round 4` then `SPEED-UP`), linked by `carried_answer` — and a
single stated solve figure covering BOTH halves. **Three instances across two trials**, e.g.
`$1,000 = $700` of wheel calls `+ $300` of speed-up, and `$1,950 = $1,050 + $900`.

**PUT THE WHOLE FIGURE ON THE SECOND ROUND — the one the solve happened in — AND SAY IN ITS
`stated_totals` NOTE THAT IT SPANS BOTH, NAMING THE SPLIT.** Nothing else is honest: on the
speed-up alone it is over by the wheel half, on the wheel round alone it is over by the
speed-up half, and splitting it invents two figures the page never wrote.

**KEEP THEM AS TWO ROUNDS, matching the page's headings**, because the headings are what the
splitter and every join key on. A shard flagged that the `carried_answer` passage and the
two-phase passage point different ways here: `carried_answer` is the one that applies, since
two-phase describes a SINGLE heading whose round converts mid-way, a different shape.

**A CONSUMER MUST KNOW THE CONSEQUENCE:** the wheel round then states no figure of its own and
goes unchecked, while the speed-up's figure will not reconcile against speed-up calls alone.
That is the source's shape, not a defect.

#### ONE FIGURE GOVERNING TWO SEPARATE CALLS

**TWO WORDINGS, AND THEY MEAN OPPOSITE THINGS.** (Corrected 2026-10-04. This section used to
treat both as one joint figure, and six census1 claims across five episodes contradicted it.)

1. **`$X <A> and <B> singles` is PER LETTER: EACH call is worth `$X`.** `$500 G and L singles`
   is two spins that both landed on $500 — two consonants called separately take two spins, and
   the recapper groups them because the value repeats. Record both calls with `value: X`.
   Measured over the 43 extracted rounds carrying this wording (`check.py singles`, G7 on each reading):
   the per-letter reading reconciles **34**, the joint reading **22**; **15** rounds close ONLY
   per-letter and **3** only jointly — two Prize Puzzle solves, where the prize and the floor
   muddy the stated figure, and one Crossword round. Readers had already been recording it per-letter in most of them.
2. **`$X worth of <two D's and two N's>` is ONE TOTAL** across the calls it names. Record the
   calls SEPARATELY, as the page's letters dictate, put the whole stated figure on the FIRST
   with `value_form: "leading"`, and say so in the call note. Splitting the figure between them
   invents a per-call value the page never stated.

If a round's arithmetic contradicts the reading its wording gets here, transcribe what the page
says, note the contradiction, and file a claim — do not silently switch readings.

Where one of the two calls is also a wedge landing whose value a rule supplies, leave that call's
`value` null and let the rule price it — the round then closes once rather than twice.

#### A MISSED `stated_totals` COSTS THE ROUND ITS MONEY CHECK ENTIRELY

`stated_totals` is the ONLY thing gate G7 compares the calls against, so a round without
one is never money-checked at all — whatever else is right about it. Measured: **169 of 642
trial rounds carry no `stated_totals`, and in 52 of them the recap states one plainly.**

The form to catch is a solve verb followed by `for $N`:

> `solves REVERSIBLE SWEATER for $6,400`   `solve for $12,100`   `solve for $2,750`
> `solved FAST-TALKER, HIGHEST BIDDER, SOLD for $4,200`   `solved SIGHTSEEING TOUR for $8K`

Record it with `kind: "solve"`. **Do NOT confuse it with a call value** — `Heather: $500 N,
$650` and `for sorry Heather: $500` are per-call figures and belong nowhere near this field.
The distinguishing feature is a SOLVE verb, and the figure covering the whole round.

The other 117 genuinely print no figure, which is a real limit of the source: leave the
field out and note it. Do not reconstruct a total by summing your own calls — that would
make G7 compare the calls against themselves and pass every round vacuously.

**ONE ROUND CAN HOLD BOTH A WHEEL PHASE AND A SPEED-UP PHASE, and `phase` says which
half each call is in. This is keyed off the PROSE, NOT off the round's `type`.** When a
puzzle runs out of time it is finished in speed-up mode under the SAME heading, so one
round holds two phases priced two different ways:

> Marc landed on $10K...but B stood for bad. ... **The board for S-U mode...**
> Consonants were worth $5K apiece! / Erica: F (DUD) / Marc: two G's

Keep it as ONE round -- do not invent a second label, and do not split it; the source
presents one puzzle and turn accounting works straight through.

**THE TASK FILE USUALLY TELLS YOU when a round is one of these: it carries
`"holds_both_phases": true`.** ~1,300 rounds do. **But the flag is a HINT and is NOT
exhaustive — READ THE PROSE, and if a round holds both phases without the flag, mark it
anyway and say so in your report.** Three agents have now found rounds the flag missed,
each a phrasing its detector did not cover, and each was handled correctly by reading the
transition sentence instead. A flag that is absent proves nothing. Trust that over the round's `type`, which
names one phase and is wrong about the other half. If the flag is present and you mark
no call's `phase`, EVERY call in the round is recorded with "whether it spun is unknown"
rather than an answer, so the flag is the one place this rule is not optional.

**Mark the half the round's `type` gets WRONG, because that is the half that loses
data.** An unmarked call is read as whatever the round's type implies, so:

| the task file types the round | mark these calls | what happens if you do not |
|---|---|---|
| `wheel` (247 rounds) | every call from the transition on, `"phase": "speed_up"` | its speed-up calls are priced as spins, **inventing** a wheel space |
| `speed_up` (79 rounds) | every call BEFORE the transition, `"phase": "wheel"` | its wheel calls are treated as spinless, **losing** a real spin the prose states (`$300 T`, `landed on $10K`) |

Marking both halves explicitly is always correct and never wrong, so when in doubt mark
every call. Set the round's `speed_up_rate` as usual either way.

    {"player": "Erica", "letter": "F", "value": null, "value_form": null, "count": 0,
     "outcome": "miss", "penalty_waived": false, "phase": "speed_up"}

**The transition wording.** `The board for S-U mode`, `S-U mode`, `S-U time`,
`shifted into S-U`, or `the remaining/leftover/last consonants were worth $N`. Careful:
a bare `Consonants were worth $N apiece` is what EVERY ordinary speed-up says -- 2,456
of them -- so inside a round already typed `speed_up` it states the RATE and signals no
transition at all. It only implies one in a round typed `wheel`, which has no business
stating a per-consonant rate.

**Why this field is necessary and cannot be derived.** A speed-up call involves NO
spin, and these calls normally carry no `value` at all (the rate is round-level, per
the rule above) -- so nothing in the remaining fields distinguishes one from an
unpriced wheel call. The `wedge`/`value`/`count` fields stay exactly as they would be
otherwise; `phase` only says which half of the round the call belongs to.

**A useful check the recaps often give you for free:** a two-phase round usually prints
the board AT the transition, and that board shows exactly the WHEEL-phase hits. Three
agents verified their phase boundary this way independently -- if a letter you put in
the speed-up half is already lit on the transition board, the boundary is too early.

A figure attached to a SOLVE (`solves for $6,100`) is the round total, not a call
value: `solve` calls always get `value: null`.

**A PRIZE'S `worth $M` IS NEVER A `stated_totals` ENTRY.** `stated_totals` exists for money a
player HELD, and G7 reconciles it against call values; a trip's appraised value is not
cash and reconciles against nothing. So when a round's ONLY figure is a prize's worth —
`the FCC Angkor by Avani in Siem Reap, CAMBODIA worth $12,500` — that round has NO
stated total, which is a normal outcome and not a gap to fill. Put the worth in the
round `note` if it is useful.

This also removes a judgement call three agents each made differently. It is NOT the
same question as the recapper folding a prize's worth into a STANDINGS figure, which he
does uniformly from S22 (see `RULES.md`); that is his notation for a running total, and
it is why a standings line carrying a prize name cannot be read as cash either.

Prize wedges, gift tags, Free Spin, Wild Card, Jackpot and Express letters get
`value: null` with a real `count` — **and a `wedge` naming what was landed on.**

### `wedge` — record WHAT the spin landed on when no figure is given

Measured over wheel-round consonant hits that carry no value, 108 of 109 have no
dollar figure anywhere in the prose. The recapper names the WEDGE instead, and we were
discarding it. Without it you cannot tell a Top Dollar spin (worth real money) from a
gift tag (a $1,000 plate plus the $500 space beneath it) after the fact.

So when a call names a wedge, put it in `wedge`, verbatim and uppercased:
`"TD"`, `"WC"`, `"MW"`, `"MDW"`, `"JACKPOT"`, `"FS"`, `"FREE PLAY"`, `"EXPRESS"`,
`"DOUBLE PLAY"`, `"BM"`, or a prize name such as `"HAWAII"` / `"GIFT TAG"`.
Omit `wedge` when the spin landed on an ordinary cash space.

**`SL` is NOT a wedge — my earlier list was wrong.** It is the SAME LETTER *category*
bonus, awarded for the puzzle's gimmick, not a space on the wheel. A call reading
`SL Bonus of three R's for DICK's gift tag` landed on the GIFT TAG; the SL bonus is a
separate payout. Record `wedge: "GIFT TAG"` and put the bonus in a `note`. This will
recur in every SAME LETTER round.

### `token_used` — a held token being SPENT is not a spin

`wedge` says what a spin LANDED on. Playing a token already held is a different
event with no spin at all, and two agents independently reported having nowhere to
put it. So when a call is made by spending a token, set
`token_used` to `"WC"`, `"FS"` or `"DOUBLE PLAY"`.

- `2 H's for WC` -> the spin LANDED on the Wild Card: `wedge: "WC"`.
- `uses her WC to get a $700 F` -> the token is SPENT: `token_used: "WC"`, no `wedge`,
  because no spin happened.
- `used FS` after a miss -> `token_used: "FS"` **and** `penalty_waived: true`.

A call with `token_used` and no `wedge` is correctly reported as not having involved
a spin, which keeps spin statistics honest.

**TWO tokens spent on one call: `token_used` holds the one whose EFFECT this call records,
and the other goes in the note.** `used DP ... WASTED (BANKRUPT) and used FS` spends both
on the same spin. The field holds one string, and making it a list would be a breaking
change for a handful of rounds, so the tie-break is fixed: the token that WAIVED the
penalty is the one recorded, because that is the fact the call's own `penalty_waived`
depends on. Name the other in the note. Two agents hit this and resolved it differently,
which is the reason for the ruling rather than the frequency.

**A VOID FINAL-SPIN LANDING IS NOT A CALL.** In a Speed-Up the final spin is sometimes
re-spun until it lands on a value -- `Dane spins LaT twice in a row and the BANKRUPT near
$650` before a value comes up. Those landings set the RATE; they are not letter calls and
not turn events. Record them in the round `note` and emit NO call for them. Emitting
`lose_a_turn`/`lose_a_turn`/`bankrupt` would invent three turn-enders in a round where
control passes after every call anyway, and would put three phantom entries into wedge
statistics. Corroborated by the recaps' own ledgers, which exclude such landings from
BANKRUPT TRASH. Rare -- a handful corpus-wide -- but an agent flagged it as the call it was
least sure of, and the spec said nothing.

**Transcribe only — still never infer a value from the wedge.** Several wedges have a
fixed amount and several genuinely do not (Top Dollar varies by round AND era, the
Jackpot accumulates, a prize pays $0 per letter before S30 and $500 from S30; a 1/2 CAR/KIA plate $500 from S29).
`math/RULES.md` has the table;
analysis joins it later. Your job is to say what was landed on.

### Locators are not what was landed on

A recap often describes WHERE a space sits rather than naming it. Those references
locate; they are never the value and never the wedge.

- `MW near $900` -> `wedge: "MW"`, `value: null`. The $900 locates the Mystery Wedge.
- `MDW's right side`, `$10K's right side`, `the other side of $10K` -> the spin landed
  on a **BANKRUPT** (one-peg wedges are flanked by them, see RULES.md). Record
  `outcome: "bankrupt"` and leave **`wedge` EMPTY** — the MDW or the $10K is only the
  landmark being pointed at, not the thing landed on.
- `BANKRUPT near $600` -> `outcome: "bankrupt"`, no wedge, no value.

A testing agent populated `wedge: "MDW"` for one such reference and left it empty for
another in the same shard, then flagged its own inconsistency. The rule above is the
resolution: **if the prose is pointing AT a landmark to say where the spin stopped,
the landmark does not go in `wedge`.**

**Vowel purchases get `value: null`, NOT 250.** Every calibration agent raised this,
so it is stated outright: the $250 is a rule constant, not something the recap wrote,
and RULE 2 records only what was written. `outcome: "buy_vowel_hit"` already carries
the fact of a purchase, and downstream can apply the $250 itself. Note the charge is
per PURCHASE, not per occurrence — buying E when the puzzle holds three E's costs
$250 once.

## RULE 3 — turn structure, and its three exceptions

In a WHEEL round a contestant keeps calling as long as they keep HITTING. Their turn
ends on exactly one of: a **miss**, **BANKRUPT**, **LOSE A TURN**, a **repeat** (a
repeated letter costs the turn just like a miss), or a **solve attempt** right or
wrong. So when the prose moves to the next player, the previous run MUST end on one of
those. **A run ending on a bare letter with no other explanation means that letter was
a MISS.** This is how misses the prose never labels are recovered, and it is the single
most important thing this pass produces.

Misses are written whimsically: "R for rats", "P for phooey", "instant dud of T",
"baffling K call", "D trap", "craps out w/ C", "whiffed w/ P", "struck out w/ M".
**"L for loss of turn" is a MISS on L**, not a Lose a Turn — a real one is written bare
as "LaT" with no letter.

### Exception 1 — Speed-Up rounds
Play ROTATES after every call, hit or miss. The rule above does not apply; a run
ending on a hit is correct. Do not mark speed-ups unclear for this.

### Exception 2 — Free Play (seasons 27-38 only)
The Free Play wedge lets a contestant call a letter with **no penalty if it is wrong or
already called**, so the run CONTINUES past that miss. Record the true outcome
(`miss` / `repeat`) and set **`penalty_waived: true`**. Affects ~1,555 wheel rounds.

### Exception 3 — Free Spin (seasons up to 26)
A held token played AFTER losing a turn to take another spin. When the prose says "used
FS", the run continues past whatever ended it: record the terminating call normally and
set **`penalty_waived: true`** on it.

**SPENDING the token and LANDING on the wedge are different events and the prose says
which.** Only spending waives anything.

- `used FS`, `used her Free SPIN` — the token is SPENT. `penalty_waived: true`.
- `B (FS)`, `two H's for Free SPIN`, `one M on Free SPIN` — the contestant merely LANDED
  on the wedge and collected the token. **No waiver.** A miss on that call ends the turn
  as normal.

Measured across the corpus: 798 rounds spend a token, **1,158 merely land on the wedge**.
Treating the second as a waiver would wrongly excuse turn-ending misses in over a
thousand rounds, and the turn-accounting gate would pass them.

Era matters — recaps abbreviate both as "FS". Free Spin runs to S26, Free Play is
S27-S38, neither exists from S39.

## RULE 4 — vowels and wedges

- A vowel costs a flat **$250** in wheel rounds, **including during an Express run**.
- **PER VOWEL LETTER PURCHASED, AND SEVERAL LETTERS NAMED IN ONE CLAUSE ARE SEVERAL PURCHASES.**
  `one I, two O's, two A's, and three E's` is **FOUR** purchases at $250, not one, and not eight.
  A shard measured this as the most-repeated discrimination in its whole episode set — **7 closes
  where the one-purchase-per-clause reading breaks the round**, e.g. a stated $7,350 that the
  clause reading makes $8,100. The per-OCCURRENCE reading is wrong in the other direction and is
  separately excluded 9 times over, e.g. a stated $11,000 that per-occurrence makes $10,250.
  The spec previously gave only the one-letter-many-occurrences case and left the several-letters
  case to be inferred.
  A vowel that hit is `buy_vowel_hit`; a bought vowel not in the puzzle is `miss`.
  **A vowel that MISSES was still bought, so it still costs $250.** Rounds close to the
  dollar only with the failed buy charged; deducting only on `buy_vowel_hit`
  under-counts.
  - **The SHOW occasionally fails to apply the charge, and the recapper says so when it
    happens.** Four explicit statements corpus-wide, at S14, S17 and S32: `not $2,550 as
    displayed because they didn't deduct $250 for his O purchase`, `they didn't deduct
    $250 for either the A or I buys`. He is CORRECTING the scoreboard, so this is a
    production slip rather than a rule that varies by era — and his figure is what the
    player actually banked. When you meet one, the round will NOT reconcile with the
    charge applied: transcribe the calls normally, and note the discrepancy rather than
    adjusting a value to force a close.
- **In a Speed-Up, only the SOLVER banks anything.** Other players may call correct
  letters and gain nothing; a stated speed-up figure is the solver's OWN letters at
  the round rate, not every letter revealed. Three independent reconciliations.
- **Speed-Up vowels are FREE** — a vowel there is a plain `hit`.
- **A FREE PLAY vowel is also FREE, so it is a plain `hit` too** — never
  `buy_vowel_hit` — with `wedge: "FREE PLAY"` recording why. `buy_vowel_hit` means a
  vowel was BOUGHT, and downstream deducts $250 for one; a Free Play vowel cost
  nothing, so tagging it that way invents a charge that never happened, silently,
  across the whole S27-S38 Free Play era. (A Free Play vowel that MISSES is an ordinary `miss` with
  `penalty_waived: true` — see RULE 3 Exception 2 — since the turn does not end.)
- **Y is always a consonant**, valued or not.
- **Express**: consonants $1,000 each, vowels still $250. A wrong letter is a
  **BANKRUPT** — but only once the contestant has chosen to PLAY. A wrong letter on
  the landing call itself is an ordinary miss. Record `bankrupt` after the miss only
  when the run was already underway.
- **Mystery Wedge**: $1,000 face, or a flip giving **$10,000 or BANKRUPT**. A flip that
  "went bust" / "oops" / "sorry" is a `bankrupt`.
- **Any one-peg wedge flanked by BANKRUPTs** — the Million Dollar Wedge, and the
  1990s $10,000 wedge — means a reference to its "left side" / "right side" is a
  `bankrupt`. The $10,000 case reconciles arithmetically against the recaps' own
  BANKRUPT TRASH totals.
- **Jackpot**: won only by landing on it, calling a correct letter and **SOLVING AS THE VERY
  NEXT ACTION**. "In the same turn" is not enough, and that wording cost five shards a
  contradiction each — see RULES.md's `THE JACKPOT MUST BE SOLVED IMMEDIATELY`. One further
  spin and the pot is forfeit, even though the turn never ended.

### A round LABEL is not a rule signal — read the prose

A round called `PP/Express Round` often has no Express landing and no Express run
anywhere in it; four rounds in one batch were labelled that way with only the Prize
Puzzle firing. The label names the round's SLOT in the show, not what happened on the
wheel. So never apply Express pricing, or any other rule, because of what a round is
called — apply it because the prose says the spin landed there. (Nothing downstream
currently keys behaviour off these labels, and it should stay that way.)

#### A WRONG SOLVE CARRIES `said`, ON A WHEEL ROUND TOO

A shard reported that a quoted wrong answer on a wheel round *"has nowhere to go but a note"* —
one contestant said `DREAMING ON THE SEASHORE` against `DREAMING OF`. The toss-up `buzz` schema
has had `said` from the start; a wheel `call` with `outcome: "wrong_solve"` takes **the same
field, with the same meaning**: what they actually said, `null` when not recoverable.

**IT MAY BE A LIST, BECAUSE ONE SENTENCE CAN QUOTE TWO WRONG ANSWERS.** `Andy: T (got the
number wrong w/ THE FOUR SENSES and THE SIXTH)` is one correct letter and **two** quoted wrong
answers. A shard had to emit two separate `wrong_solve` calls to keep both, which preserves the
guesses — dropping one is the deletion this spec calls the costliest error — but asserts two
solve windows where the page describes one. So `said` on a call accepts **either a string or a
list of strings**, matching the bonus round's `said`, and one `wrong_solve` carries them all.

**THE STRING IS SOMETIMES A FRAGMENT OF THE *RIGHT* ANSWER, NOT A WRONG ONE.** A shard recorded
`said: "SOMEONE"` from *"all he said was the first word of SOMEONE…"*, and flagged the
consequence: a consumer screening `said` for near-misses sees a string that is **correct as far
as it goes**. Record it anyway — a one-word attempt against a board reading `S_M__N_ __S ___N
SL___IN_ IN M_ ___` is a legible failure — but know that `said` holds two kinds of thing: a
wrong answer, and an answer that stopped. The same applies to a bonus round quoting only the
top word.

It is worth the field for the reason `said` earns its place everywhere else: a wrong answer must
still FIT the board it was said against, so the string is what separates a real wrong solve from
a misparse — and a near-miss like `DREAMING ON THE SEASHORE` is exactly the kind of guess a
strategy question is about.

## RULE 4b — ALWAYS record who solved **(required, not optional)**

Every round that was solved MUST end with a `solve` call naming the player:
`{"player": "Liz", "letter": null, "value": null, "value_form": null, "count": 0,
"outcome": "solve", "penalty_waived": false}`.

These are required: a field emitted only sometimes is unusable.

**Who solved a round is primary data, not bookkeeping.** It carries who won each
round, whether a player solved early or kept spinning, and who therefore controlled
the next round. A failed attempt is a `wrong_solve` call the same way, including in
speed-up rounds. Record both; they are among the most valuable things this pass
produces.

### A BLUNDER VERB AND A LETTER: THREE OUTCOMES, AND THE DEFAULT IS A `miss`

`FLUNKED OUT`, `BOMBED OUT`, `STRUCK OUT`, `WASHED OUT`, `CRAPPED OUT`. Measured over
788 occurrences, **94.2% name a letter that was actually CALLED**, so the default
reading is a `miss` carrying that letter. Of the 94 that sit in an episode with a
penalty box, the named letter is in the box's own DUDS list **85.1%** of the time,
against one case the box logs as a missolve -- the independent oracle agrees.

**Why the letter matters more than the label.** Filing one of these as a `wrong_solve`
sets `letter` to null, which does not mislabel the miss, it DELETES it. The miss ledger
is the most important thing this pass produces, so this is the costliest single error
available here. But the opposite error is just as bad: inventing a miss that never
happened corrupts the same ledger. Hence three cases, not two.

**1. The letter was CALLED -> one `miss` with that letter.** The framings vary a lot;
these are all the same thing:

| prose | record |
|---|---|
| `FLUNKED OUT WITH P on $3,500` | `miss` on `P` -- `$3,500` is the spin |
| `BOMBED OUT with D on $400- DALMY?!` | `miss` on `D` -- `DALMY` is the word it wrecked |
| `BOMBED OUT on the very next pick of M` | `miss` on `M` |
| `BOMBED OUT BIG TIME with a purchase of U` | `miss` on `U` -- a bought VOWEL that missed, still charged $250 |
| `BOMBED OUT w/ a FOOLISH DUD OF J` | `miss` on `J` |
| `FLUNKED OUT thinking the last consonant was an H` | `miss` on `H` |
| `BOMBED OUT thinking the last remaining consonant is M` | `miss` on `M` |
| `struck out w/ R and M, respectively` | TWO `miss` calls, one per player, in rotation order |

The pattern to read for is a letter introduced by `with` / `w/` / `on` / `of`, or named
as what a `letter`/`consonant`/`vowel` `was`/`is`. A word shouted afterwards
(`DALMY?!`, `COMES, sir?!`) is the recapper mocking what the letter produced.

**2. A correct letter, THEN a quoted wrong answer -> TWO calls: a `hit` AND a
`wrong_solve`.** A hit buys ~3 seconds to answer, so one sentence can hold both events:

> `Jennifer: G (she's way off w/ SINGER- & SWINGER-FUN)`
> -> `hit` on `G`, then `wrong_solve` with `letter: null`

Collapsing this into one call deletes a real HIT. The tell is that the letter is
correct and a whole ANSWER is quoted; three such hits were nearly lost in one round.

**3. A COUNTERFACTUAL -> no call for that letter at all.** `would've`, `could've`,
`almost`, `nearly`, `was about to`: the letter was never called, and the sentence
usually states the real turn-ender outright.

> `he takes too much time picking the very last letter (he would've BOMBED OUT w/ V)`
> -> `timeout`, `letter: null`. **No `V` miss.** `V` was never said.

Rare -- exactly ONE case in the corpus -- but it is here because it fails in the
direction that INVENTS a miss, and one invented miss is worse than a missing rule.

**What is NOT in scope.** The trigger is the verbs listed above. `BUGGED OUT` in
`BUGGED OUT is slang according to Marc, but the problem was the B was no good` is the
player's wrong ANSWER, which merely ends in "OUT" -- a `wrong_solve`, and the `B` there
belongs to a different call earlier in the round. Likewise `she left out the Y in her
answer` describes what was missing from a spoken guess, not a letter called.

### Recapper shorthand that is NOT a wedge and NOT a value

Agents have repeatedly had to guess at these. Verified against the corpus:

- **`(NMV)` = no more vowels**, `(NMC)` = no more consonants. An annotation that the
  puzzle holds no more of that letter type. Measured over 1,787 and 734 occurrences:
  the letter immediately before the tag is of the matching type **99%** of the time.
  Record the call normally; put nothing in `wedge` or `value`.
- **`PR` = the recapper's PERSONAL RECORD note, NOT money and NOT a wedge.** He marks a
  solve that beat the player's best so far, and `PR #2` is a second one. Measured at
  **3,096 occurrences, of which 1,870 sit immediately after a dollar figure** —
  `for $6,200 — PR`, `worth $12,500 – PR #2` — which is exactly why it gets a line here:
  the position makes it read like part of the value. Record nothing for it.
  - The one form that is NOT the annotation: `PR worker` in a contestant bio, which is
    public relations.
- **`(complete board)`** — the call finished the puzzle. Not a wedge.
- **`(DUD)`** — a miss, which `outcome` already carries.


## RULE 5 — never invent, and say so when you stop

Before writing each file, check:
- every `hit` / `buy_vowel_hit` letter appears in that round's `known_answer`
- every `miss` letter is absent from `known_answer`
- **every letter REVEALED on the final board is accounted for by one of your hits**
- every player run except the last in a WHEEL round ends on a terminating outcome,
  unless `penalty_waived` is true on that call

**The board-coverage check is the one that catches a DROPPED CALL, and it was missing
from earlier versions of this spec.** The first two checks both pass happily when a
call is absent: the hits you did record are all still in the answer, and the misses
are all still absent. Only the board notices that a letter got revealed by nobody.
Two contradicted rounds were traced to exactly this — a board showing `E` and `R`
that no recorded call explained.

If a revealed letter is unaccounted for, re-read the prose for the call you missed.
If the prose genuinely does not contain it, that is a recapper omission: mark the
round `gapped` and say so, rather than shipping a silently incomplete sequence.

**KEEP THE LETTER. A revealed letter is PROOF it was called, so record it rather than
dropping it.** Mark the round `gapped`, and emit one `hit` call per unexplained
revealed letter with `player: null`, `value: null` and `inferred: ["player", "order"]`,
placed where the prose implies it happened (at the end if there is no clue):

    {"player": null, "letter": "F", "value": null, "value_form": null, "count": 1,
     "outcome": "hit", "penalty_waived": false, "inferred": ["player", "order"],
     "note": "the board reveals F but the prose narrates no call for it"}

The commonest source of this is a TERSE SPEED-UP, where the recapper prints the final
board, a `DUDS:` line and the solve, and narrates no hit calls at all -- ep 768's
Speed-Up reveals `F L N R S` with not one of them written. WHICH letters were called is
the primary output of this pass; WHO called them and in what order is secondary. So
never discard a letter the board proves was called merely because the caller is
unknown -- a letter with a null player is far more useful than a missing letter, and
`gapped` plus `inferred` already tells a consumer exactly how much to trust it.

**The check's own failure mode: it can be satisfied by CHANGING a letter instead of
by finding the one you missed. Do not let it be.** A frequent and legitimate case is a
recapper typo — the prose names a letter that was *already called*, which would end
the turn, while the player visibly keeps going, and the board reveals exactly one
unaccounted letter of matching occurrence count. Record the corrected letter with
`inferred: ["letter"]`. But the board alone must never be your whole argument, because
"it makes coverage pass" is equally true of a letter you made up. **Put the
corroboration that is INDEPENDENT of the board into the call's `note`** — the repeat
that would have ended the turn, the occurrence count matching a stated "pair", the
solve total that reconciles. A note that says only "the board reveals X" is the one
shape of this call a reviewer cannot check, and `python3 math/check.py inferred-calls` exists to
pull every one of them out for exactly that reading.

If a round cannot satisfy these, emit
`{"label": ..., "calls": [], "unclear": true, "why": "<short reason>"}`.
Accuracy beats coverage. Never invent a call to make a check pass.

Mark a round unclear, with the reason, ONLY when it cannot be extracted at all:
- its prose plainly contains TWO different puzzles and `known_answers` offers no match
  for the letters actually called
- no answer is available from `known_answers`, `carried_answer`, or the prose

A null cycle is NOT an unclear trigger any more — it is `ordering: "gapped"` with a
`gap` marker at the hole. Extract everything either side of it.

### WORKED-OUT VALUES: fill a missing money value when the page forces it (2026-10-11)

**The user's decision: a worked-out value, clearly labelled, beats a blank.** Until now a
round with skipped play or an unprinted prize worth was simply left without money (about 8%
of all money rounds). When the page's OTHER figures force the missing value, work it out.
Everything worked out is labelled, and the validator reports it as `derived` — it adds up by
construction, so it is never counted as confirmed.

- **Skipped play.** When the recap skips a stretch ("after a lot of work, Kim solved") and a
  printed figure pins that stretch's money — the player's solve total, a `lost $N`, a
  standings change — put it on the `gap` marker: `"player"`, `"value_derived"` (the stretch's
  money, net of any vowels bought in it) and `"derivation"` (the arithmetic, one line). Use the
  turn order to decide whose stretch it was. Mark every letter you recover from the board
  inside that stretch `"in_gap": true`, so its money is not counted twice.
- **A prize whose worth the page never prints.** When a round figure carries the prize and the
  prize is the ONLY unknown, record `prizes[].figure` with `"figure_source": "derived"` and a
  `"derivation"`.
- **Only when forced.** One unknown against one printed figure, per player. If two unknowns
  share one figure, leave both blank and say so in the note — a guess is worse than a blank.
- **A category bonus whose amount the page never prints** (the standings show it, or a round
  figure includes it): `category_bonus.attempts[].amount` with `"amount_source": "derived"` and
  a `"derivation"`.
- **A worth printed ANYWHERE on this episode's page is printed, not worked out.** A
  preview line, another round, a closing summary, a phrase like `two D's for the $4K travel
  GC` — record it as an ordinary `figure` (no `figure_source`), and name the prize in `item`
  the way the page does: the validator matches a week's prizes by those words.
- The validator recomputes every derivation and REFUSES one with no arithmetic.

If `known_answer` is null but the prose states the answer outright and every call
checks against it, extract the round and **record that answer as `prose_answer` on
the round** — a note is not enough. The validator falls back to comparing your hits
directly against the board when it has no answer string, and that comparison is the
weakest form of the gate: it cannot tell a dropped call from a board the recapper
mistyped, so a correct round gets charged with a defect it does not have. With
`prose_answer` present the validator can check the board against the answer and name
the real culprit. (Measured: episode 156856's Mystery Round was extracted correctly
against a prose-stated `SUN-DRENCHED BEACHES`, and was the one remaining G1 failure
in the first clean trial purely because the answer lived in a note.)

### A CROSSWORD has a word SET, not an answer — record `crossword_words`

A Crossword round puts several interlocking words on a grid, so there is no single
answer string and `known_answers` is empty by construction. **266 of the 673 crossword
rounds print no grid either**, which leaves them with neither an answer nor a board and
so ungateable — three rounds in one batch were abandoned for exactly this, each with
complete, self-reconciling prose.

When the prose names the words (`She solves DIPLOMA, GOWN, CAP, PARTY for $2,550`;
`WAGON and CENTER are the across words`), record them on the round as
`"crossword_words": ["DIPLOMA", "GOWN", "CAP", "PARTY"]` and extract normally. The
validator then checks MEMBERSHIP against the union of those words: every hit must occur
in some word, and no miss may. Do not put a word set in `prose_answer` — that field is
a single answer string and a set there will be scored as one.

**`crossword_words` is for the round with NO GRID. Where a grid IS printed, the grid
governs** — it pins every revealed cell, which is stronger than membership — and the
validator ignores the word set there. Recording one anyway is harmless and useful
documentation, so do it when you can, but the grid is what the round is checked against.

**A PARTIAL word set is worse than none.** The recaps very often name only the ONE word
the solve sentence happens to quote while the grid carries the rest, so `["TOFFEE"]` for
a four-word grid would fail membership on every letter living in the other three — a
correct round convicted by its own incomplete evidence. So: record the set only when you
have ALL of it, whether from the prose or from words the grid shows complete. If you can
only name some of the words and there is no grid, record NO word set, **extract the calls
normally**, and say in the round `note` that no word set was recoverable. The gates that
need an answer go n/a by themselves.

**Do NOT mark such a round `unclear`.** `unclear` costs the round every one of its calls,
and a crossword with an incomplete word set still has a readable, reconcilable call
sequence — throwing 11 good calls away to signal a missing ANSWER is the wrong trade. This
paragraph previously said the opposite and directly contradicted the ruling under RULE 1;
an agent following this file top-down hit the contradiction in `rand2` and kept 12 good
calls only by preferring the ruling. Corrected 2026-09-28 so both passages now agree.

**Counts on a crossword are BOARD-CELL counts, not occurrences across the word set.**
The words INTERLOCK and share cells, so a letter sitting on an intersection is ONE cell
paying ONCE while appearing in TWO words. `GUM` crossing `MAIL` at the `M` is one `M` on
the board and two `M`s in the word list. Read `count` off the board or the recapper's own
"pair"/"trio", never by summing across the words — and expect the two to disagree.

(The earlier version of this paragraph said that example gave "a pair on the board while
the word list holds three", which is not arithmetic any two such words can produce. The
rule was right and the numbers attached to it were not, which is worse than saying
nothing: an agent checking the example against the rule finds they disagree.) That is grid geometry, not a dropped call, and the validator does not check
counts on these rounds.

If the prose does NOT name the words and there is no grid, record NO word set, **extract
the calls normally**, and put what you can read in the round `note`. The gates that need
an answer go n/a by themselves.

**Do NOT mark it `unclear`.** This paragraph previously said to, and that was the THIRD
copy of the same contradiction in this file — two were corrected on 2026-09-28 and this one
survived, so an agent hit it again the next day. `unclear` costs the round every one of its
calls; the two rounds affected in that batch carried 12 and 16 calls and both reconciled to
the dollar. A missing ANSWER is not a reason to throw away a readable, self-consistent call
sequence.

**A board that contradicts ITSELF is a source defect, not your problem — but say so.**
The physical board reveals EVERY occurrence of a called letter at once, so a letter
shown lit at one occurrence and blank at another is impossible, as is a word whose
cell count differs from the answer's letter count. When the unexplained letter traces
to one of those, keep the round `exact`, record `prose_answer` (or the known answer),
and put the inconsistency in the round `note` — do NOT mark it `gapped`, and do NOT
invent a call to light the cell. 156856 printed `D R _ E N C H _ D`, nine cells for
the eight of `DRENCHED`, with `E` lit there and blank in both of `BEACHES`' E's.

**`known_answers` and `carried_answer`.** A round may legitimately hold SEVERAL
puzzles, so the task file carries `known_answers` as a list — match the calls to
whichever one they check against, rather than assuming the first. And when a final
spin is called MID-ROUND, one puzzle is split across a wheel fragment and the
following Speed-Up; the fragment then carries `carried_answer`, the continuation's
answer. Extract against it. Such a fragment correctly has NO solve call (the solve
happens in the Speed-Up half) and its last run correctly ends on a hit, because the
round was cut short rather than a call being missing.

**Crossword rounds ARE extractable — do not mark them unclear.** The board holds 3-5
interlocking words, so there is no single answer string. You do not need one.

Every letter revealed on the final board is exactly a letter that was called and hit,
because a wheel round reveals nothing for free. So when a round has NO answer but DOES
have a board, validate against the board instead:

- every letter you mark `hit` / `buy_vowel_hit` must appear on the final board
- every letter you mark `miss` must NOT appear on it
- together, your hits should account for the whole revealed board

Mark such a round unclear only if it has no usable board either.

## TOSS-UP and BONUS rounds — EXTRACT THEM. The schemas are here.

**An earlier version of this file told you to SKIP `toss_up` and `bonus` rounds. That was
wrong and it has been removed.** The instruction existed to save LLM cost across 6,377
episodes, and the cost it was avoiding turned out not to exist. In the meantime both round
types were handled by regex pattern-mining, which performs badly: toss-up buzz coverage was
**81% with no independent oracle**, and bonus-round OUTCOMES were decided for only **24.6%**.

Measured head to head on 20 episodes (164 rounds), agents reading the same recaps got
**60 of 60 toss-up rounds (100%), 74 buzzes, and 20 of 20 bonus outcomes (100%), with ZERO
rounds unreadable** — against 0 and 0 for the pattern-mining on those same episodes. The
old coverage figures were measuring the tool, not the source.

### TOSS-UP rounds

A toss-up is a race: the board reveals letter by letter and contestants buzz in.

```json
{"label": "$1K Toss-Up", "type": "toss_up", "answer": "LEMONS AND LIMES",
 "ordering": "exact", "calls": [],
 "buzzes": [
   {"seq": 0, "player": "Wanda", "said": "LEMON AND LIMES", "outcome": "wrong_buzz",
    "board_before": "_E__N_ _ND _____", "note": "dropped the S"},
   {"seq": 1, "player": "Lucy", "said": "LEMONS AND LIMES", "outcome": "correct_buzz",
    "board_before": "_EMONS _ND LIM_S"}]}
```

- `outcome` is `correct_buzz`, `wrong_buzz` or **`timeout`**.
- **MARK `timeout` AS `inferred` ONLY WHEN YOU READ IT OUT OF SOMETHING ELSE.** Where the page
  says it outright — *"she got buzzed out on what to do next"*, *"Q times out"* — the outcome is
  TRANSCRIBED and takes no `inferred`. Where you are deducing it from a comment, as in the
  worked example below of a correct answer given after the buzzer, it is inferred. A shard
  flagged that the spec's only example was the second kind while its own case was the first.
- **`timeout` IS A THIRD OUTCOME AND IT IS NOT A WRONG BUZZ.** Two shards hit it, three
  instances (*"Q times out"*, plus two in one episode), and both had to force it into
  `wrong_buzz` with `said: null` — which asserts a wrong answer where the contestant gave
  **no** answer. For a corpus whose headline metric is misses, those are different events:
  a wrong buzz is a wrong guess, a timeout is nobody guessing. `said` is always `null`.
- **`team` — on a TEAM week, `player` names the INDIVIDUAL who buzzed and `team` names the
  side that banked it.** A shard found that wheel calls use the standings' team label
  (`J & C`) while toss-up buzzes name the person, *"so the two cannot be joined"* — the
  bonus schema already carries both fields and the buzz schema carried neither. Same field
  on a wheel `call` where the two differ. Where there is no team week, omit it.
- `said` is what they actually said, `null` when not recoverable. On a CORRECT buzz it is
  just the answer again and carries no information — that is expected.
- **`board_before` is the board AS PRINTED at that buzz. Never reconstruct it.** The
  recapper prints ONE board per toss-up, the state at the SOLVE, so a WRONG buzz that
  happened earlier usually has no board and takes `null`. Reusing the printed board would
  assert a state the source never recorded — and it is provably wrong in cases where the
  wrong guess is impossible against the printed letters.
- A **Triple Toss-Up** holds three puzzles: give it a `puzzles` list, each with its own
  `answer` and `buzzes`. A puzzle may take several buzzes, and a puzzle may go unsolved
  (a "Triple Stumper") — record the buzzes and no correct one.
- `calls: []` and `ordering: "exact"` keep RULE 0 uniform across round types.

### BONUS rounds

```json
{"label": "$100K Bonus Round", "type": "bonus", "player": "Wanda", "team": null,
 "answer": "FORMER OLYMPIAN", "ordering": "exact", "calls": [],
 "landed_on": "the E in GAME", "picks": ["B", "C", "M", "A"], "wild_card_pick": null,
 "board_before": "__R_ER_L____N", "board_after": "__RMER_L_M__AN",
 "said": ["MINDS"], "outcome": "bonus_fail",
 "prize_figure": 55000, "prize_item": null, "prize_won": false}
```

- `landed_on` is **VERBATIM and unnormalised** — `the E in GAME`, `what's under the third
  zero`, `the M in GAME`.
- `outcome` is `bonus_win` or `bonus_fail`.
- **`said` is a LIST**, because a team can give several wrong answers under one `player` —
  one episode has two people offering two different ones. It appears in roughly half of all
  bonus rounds and it is the most valuable field the old shape lacked.
- **`prize_figure` and `prize_item` are SEPARATE.** Roughly 40% of envelopes hold a CAR with
  no dollar value stated; putting the item in a value field conflates two things. Fill
  whichever the recap gives, `null` for the other.
- **`wild_card_pick`** names the extra consonant when the contestant spent a Wild Card,
  which buys a fourth. A five-letter `picks` list with nothing marking why is ambiguous.
- `player` is the INDIVIDUAL who spun. **In a team week the money belongs to the TEAM**, so
  put the standings label in `team` (`J&S`, `N&A`) and the individual in `player`. Without
  both, a downstream join on player silently fails for every couples episode.

### An ARCHIVAL round embedded in another episode

Some recaps carry a "Classic Bonus Puzzle" from a much older episode, with its own player,
picks, board and outcome. **It is not a round of the episode you are reading.** Do not emit
a round for it; note it and move on. Nothing in the task shape can hold a round belonging
to a different episode.

### A `Preview Puzzle` — HEADED, with a board and an answer, and NO PLAY

Some recaps open with `Preview Puzzle: THING`, a board and `A: CINNAMON`. There is no
contestant, no call, no buzz, no money and no standings effect — it is the show's teaser.
**Emit no round for it; note it and move on.**

**FOUR shards met one and all four did exactly this without being told**, each flagging that
they had invented the ruling. That unanimity is why it is now written down rather than left to
judgement: the heading looks exactly like a round heading, so a shard that guessed the other way
would emit a round with no player and no calls, and a round with no calls is indistinguishable
downstream from a round the extraction FAILED on.

Note the contrast with a round whose play the recapper merely CUT — that is a real round, and it
takes `ordering: "gapped"`. The preview puzzle was never played at all.

### A PLAYER WHO BANKRUPTS AND THEN COMES BACK IN THE SAME ROUND

A shard met this four times, and once with the same player doing it twice — three separate runs
in one round. **Record every call in the one round, in order, exactly as played.** What makes it
worth a rule is the money: that player's `lost` and `solve` figures each cover only PART of
their calls, with the Bankrupt resetting the ledger in between, and **nothing in the round marks
where the reset falls** — so a consumer summing a player's whole run in that round gets a figure
matching neither.

So when a player's stated figure covers only one of several runs, **say which calls it covers in
the `stated_totals` note.** The calls are not ambiguous; only the figure's scope is.

### A SOLVE FIGURE THAT FOLDS THE PRIZE WORTH IN

`for $10,698 cash & Greenbrier tour` is a single stated figure containing $1,000 of cash and a
$9,698 prize. Record it **as stated**, with the worth in `prizes` beside it — that is what makes
it checkable. Two shards noted the consequence and it is worth stating plainly: **a consumer
reconciling $10,698 against the calls alone will report a defect that is not one.** The round is
fine; the figure simply is not a letters-only total. The `cash & <prize>` wording is the tell,
and the `prizes` list is what closes it.

## Reporting back

State how many files you wrote, every round marked unclear with its reason, and any
judgement call a reviewer should second-guess. Those reports have caught real pipeline
bugs — a merged round, a mistyped Speed-Up, an unmatched Express header, a wrong rule
in this very file. They are not a formality.
