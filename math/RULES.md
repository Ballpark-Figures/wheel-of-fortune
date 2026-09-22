# Wheel of Fortune — the actual rules, by era

Researched 2026-09-22 from Wikipedia and the Wheel of Fortune History Wiki. This
exists because the extraction spec had been encoding what agents INFERRED from recap
prose rather than how the game works, and several "data problems" turned out to be me
not knowing the rules. Anything here that the extraction depends on is marked **[SPEC]**.

## What ends a contestant's turn **[SPEC]**

Control passes to the next contestant clockwise when they:

1. land on **Lose a Turn**
2. land on **Bankrupt** (and forfeit that round's winnings)
3. call a letter **not in the puzzle**
4. call a letter **already called that round** — a repeat costs the turn exactly like a miss
5. **attempt a solve and get it wrong**
6. take too long to decide

That is the complete list, and it is what makes the turn-accounting gate valid: a
handover with none of these recorded means something is missing from the record.

### The two exceptions that are NOT turn-enders

- **Free Play** (wedge, 2009 to end of S38). Call a consonant, call a free vowel, or
  solve, **with no penalty if the letter is wrong or already called**. Acts as a $500
  wedge. So during Free Play a miss does NOT end the run. **This covers roughly twelve
  seasons and the extraction must not flag those runs as broken.**
- **Free Spin** (token, 1974 to 2009). A held token, played AFTER losing a turn to take
  another spin. So "used FS" means the run continues past whatever ended it.

These are different mechanics from different eras and the recaps abbreviate both as
"FS". Era decides which is meant.

## Vowels **[SPEC]**

- Flat **$250**, at any point after a correct consonant, until no vowels remain.
- **Speed-Up: vowels are FREE**, so a vowel there is a plain hit, not a purchase.
- **Express: vowels ARE still bought at $250** during an Express run. (This was the
  convention pilot agents split on. Bought — so `buy_vowel_hit`.)
- Y is always a consonant.

## The Speed-Up (final) round **[SPEC]**

- The host gives one **final spin**; each consonant is worth that spin value **plus
  $1,000**.
- Vowels are free.
- **Play ROTATES after every call, hit or miss** — so the turn-accounting rule above
  does NOT apply here. A run ending on a hit is correct.
- A correct letter gives the caller ~3 seconds to solve.

## Who starts each round — and why the invariant failed **[SPEC]**

The rule CHANGED, which is why a single test of it could not work:

- **1990s:** rounds 2+ begin with the next position **clockwise from the WINNER of the
  previous round**.
- **Modern:** the **$2,000 toss-up winner** starts Round 1; rounds 2 and 3 begin with
  the next two contestants clockwise **from whoever BEGAN round 1** — not from whoever
  won.
- **From S44 (2026):** the Fortune Frenzy round determines who goes first.

Tested three formulations against the corpus and all three came out at chance
(~35/34/29), even with seat order derived from observed within-round play. The
conclusion is that this cannot be checked with regex-level parsing — identifying who
SOLVED from prose is too noisy. **Defer it to post-extraction QA**, where the solver
is an explicit `solve` outcome and the check becomes trivial.

## Special wedges **[SPEC]**

| Wedge | Era | Rule |
|---|---|---|
| **Mystery Wedge** | Round 2 | Take $1,000 face value, or flip for **$10,000 or BANKRUPT** |
| **Million Dollar Wedge** | R1-R3 | One-peg "ONE MILLION" with **one-peg BANKRUPTs on BOTH sides**. So "MDW's left/right side" in a recap means BANKRUPT. |
| **Express** | R3, since 2013 | $1,000 per consonant; choose pass or play; while playing, consonants $1,000 and vowels $250 — **but a wrong letter is BANKRUPT**, not merely a lost turn |
| **Wild Card** | | After a correct letter, call an extra consonant at the same value; or keep it for a 4th bonus-round consonant |
| **Jackpot** | 1996-09-16 to 2013-06-14 | Starts at $5,000, each spin's value added. To win: land on it, call a correct letter, **and solve, all in the same turn** |

## Wedge cash values — what is knowable, and what is NOT **[SPEC]**

A letter called on a named wedge usually has NO dollar figure in the recap, because
the recapper writes the wedge instead. The spin still landed on something, so the
`wedge` field records WHICH. Mapping that to money is only sometimes possible:

| Wedge | Cash value | Fixed? |
|---|---|---|
| **Mystery Wedge** | **$1,000** face if taken; a flip gives **$10,000 or BANKRUPT** | YES |
| **Free Play** | acts as **$500** (S27-S38 only) | YES |
| **Express** | **$1,000 per consonant** during the run | YES |
| **Million Dollar Wedge** | sits on the **$500** pink space (S31+), the **$800** orange one before | YES, by era |
| **Top Dollar** | **VARIES BY ROUND AND ERA** — currently $2,500 R1, $3,500 R2-3, $5,000 R4+ | **NO** |
| **Jackpot** | starts at $5,000 and **accumulates each spin** | **NO** |
| **Wild Card** | no cash of its own; the extra consonant pays the same spin value | n/a |
| **Free Spin** | none — a token | n/a |
| **Prize / gift tag / trip** | the prize's own worth; **no per-letter cash** | **NO** |

**Do not fill a value for the NO rows.** Top Dollar needs the round number and the
era, the Jackpot needs the running total at that moment, and a prize pays nothing per
letter at all. Recording a guess there would be inventing a number, which is exactly
what the transcription rule exists to prevent. Record the `wedge`; let analysis join
the fixed ones and leave the rest explicitly unknown.

## Toss-ups / rapid-fire

- Introduced **2000** (so no toss-ups exist before S18).
- Modern: $1,000, $2,000, then a Triple Toss-Up ($2,000 each, $10,000 for all three).
- **S44 (2026)** replaces them with **Fortune Frenzy** — 30 seconds, solve as many as
  possible, $1,000 each.

## Bonus round

- Free **RSTLNE** from **1988-10-03** (derived from our own data: the last six-letter
  pick is 1988-09-30, the first four-letter pick 1988-10-03).
- Before that, the contestant chose **five consonants and a vowel** from the whole
  alphabet, so a pick containing RSTLNE is legal in that era.
- After: **three consonants and one vowel** — **four consonants** if holding a Wild
  Card, which is why five-letter picks appear in the data.
- Ten seconds to solve.

## Crossword Round **[SPEC]**

Recurring from the **S34** premiere. The board holds **3-5 interlocking words** sharing
a theme, with a connecting clue in place of a category. Solving means saying all the
words in any order, adding/subtracting/repeating nothing — including "and".

**Consequence for us: a Crossword round has no single answer STRING, it has a word
SET.** That is why `known_answer` is null for them and why the membership checks
cannot run. Pilot agents correctly refused to guess. Fixing this needs a word-set
field, not a better prompt.
