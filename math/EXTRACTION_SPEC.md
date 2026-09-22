# Letter-call extraction spec (Phase 3)

The single source of truth for the extraction pass. Agents are pointed at this file
rather than given an inline prompt, so a rule change is one edit here instead of N
drifting copies. Every rule below exists because something went wrong without it.

## The job

For each task file, read every round whose `type` is `wheel` or `speed_up` and
extract the ORDERED sequence of letter calls. Skip `toss_up`, `bonus` and `puzzler`
rounds entirely — they carry no wheel play.

Write one result file per episode, immediately after extracting it, to
`<WORKDIR>/results/<agent>_task_<episode_id>.json`. Do not batch writes to the end:
agents do get killed mid-run, and a written file survives.

## Output schema

```json
{"episode_id": 100441, "agent": "alpha",
 "rounds": [{"label": "Round 1", "calls": [
   {"player": "Liz", "letter": "S", "value": 1800, "value_form": "leading",
    "count": 3, "outcome": "hit"},
   {"player": "Lee", "letter": "T", "value": 900, "value_form": "trailing",
    "count": 0, "outcome": "miss"},
   {"player": "Kim", "letter": null, "value": null, "value_form": null,
    "count": 0, "outcome": "bankrupt"}]}]}
```

`outcome` is EXACTLY one of:
`hit`, `miss`, `bankrupt`, `lose_a_turn`, `solve`, `wrong_solve`, `repeat`,
`buy_vowel_hit`.

## RULE 1 — a dollar figure does NOT tell you whether the letter hit

This is the rule most likely to be got wrong, and it was wrong in an earlier version
of this spec. There are two notations and they mean different things:

| Notation | example | miss rate, measured | meaning |
|---|---|---|---|
| **leading** | `$900 T`, `$1,800 S trio` | 2.2-3.7% | reliably a HIT |
| **trailing** | `T ($900)` | **23.9-34.1%** | the wheel SPACE landed on. Says NOTHING about hit or miss. |

Roughly one in four letters in the trailing form is a MISS. The trailing form appears
in every era, so do not treat it as an old-recap quirk.

**Decide hit vs miss ONLY by membership in `known_answer`.** The letter is in the
answer, so it hit; it is absent, so it missed. The money is never the evidence.

Record `value_form` as `"leading"` or `"trailing"` to match how the figure was
written, or `null` when no figure is given.

## RULE 2 — `value` is transcription, not arithmetic

Record the figure the recap states for that call, verbatim. If the recap gives no
figure for a call, `value` is `null`.

Never compute one. Do not multiply a speed-up's per-consonant rate by a count, do not
divide a group total across letters, do not infer a wedge value. The recaps are
inconsistent about whether a stated figure is per-letter or a run total, so the only
defensible record is what was written, tagged with which notation it used.

Prize wedges, gift tags, Free Spin, Wild Card, Jackpot and Express letters get
`value: null` with a real `count`.

## RULE 3 — the turn-structure rule, and where it does NOT apply

In a WHEEL round a contestant keeps calling as long as they keep HITTING. Their turn
ends only on a miss, BANKRUPT, LOSE A TURN, or a solve attempt. So when the prose
moves to the next player, the previous run MUST end with one of those. **A run that
ends on a bare letter with no other explanation means that letter was a MISS.** This
is how you recover misses the prose never labels, and it is the single most important
thing this pass produces.

Misses are written whimsically. All of these are misses: "R for rats", "P for
phooey", "instant dud of T", "baffling K call", "D trap", "craps out w/ C", "whiffed
w/ P", "struck out w/ M", "L for loss of turn" (that is a MISS on L, not a LOSE A
TURN — a real one is written bare as "LaT" with no letter).

**This rule does NOT apply to `speed_up` rounds.** There the wheel gets one final
spin and play ROTATES after every call, hit or miss, so a run ending on a hit is
correct. Extract speed-ups normally; do not mark them unclear for this.

A BANKRUPT that the player survives with a Free Spin does NOT end the run — record
the `bankrupt` and continue the run.

## RULE 4 — vowels

- In a WHEEL round (including Express), a vowel that hit is `buy_vowel_hit`; vowels
  are purchased there. A bought vowel NOT in the answer is `miss`.
- In a `speed_up` round vowels are free, so a vowel that hit is a plain `hit`.
- Y is a consonant whenever the recap gives it a value or a tag.

## RULE 5 — never invent, and say so when you stop

Before writing each file, check:
- every `hit` / `buy_vowel_hit` letter appears in that round's `known_answer`
- every `miss` letter is absent from `known_answer`
- every player run except the last in a WHEEL round ends on a terminating outcome

If a round cannot satisfy these, emit
`{"label": ..., "calls": [], "unclear": true, "why": "<short reason>"}`.
Accuracy beats coverage every time. Never invent a call to make a check pass.

Mark a round unclear, with the reason, when:
- its prose plainly contains TWO different puzzles, or `known_answer` does not match
  the puzzle the letters were called on
- `known_answer` is null and the answer is not stated outright in the prose
- a "null cycle" (an unrecorded rotation) means calls are missing

If `known_answer` is null but the prose states the answer outright and every call
checks against it, extract the round and note that you did so.

## Reporting back

State how many files you wrote, every round you marked unclear with its reason, and
any judgement call a reviewer should second-guess. Those reports have caught real
pipeline bugs; they are not a formality.
