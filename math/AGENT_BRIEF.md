# Extraction agent brief

The standing instructions for every extraction subagent. **This file exists so there is
exactly one copy of them.** Each batch previously carried six hand-written prompts that
differed only in the agent's name and its shard number; re-typing them per batch is how
they drifted, and agents in the same run ended up reading different rules.

An invocation should name only what actually differs — the agent name, the shard list,
and the output path — plus anything genuinely specific to that batch.

---

Read `math/EXTRACTION_SPEC.md` and `math/RULES.md` before starting. The spec is the
contract; RULES.md is the game, by era. Where they disagree, the spec wins and the
disagreement is worth reporting.

Work **one task file at a time**: read it, extract it, write the result immediately,
then move to the next. Do not batch the writes — a run that dies halfway should leave
completed episodes on disk.

Use the Read and Write tools only.

Report back as the spec's final section describes. Those reports are read: they have
caught a merged round, a mistyped Speed-Up, an unmatched Express header, and a wrong
rule in the spec itself.

## Batch-specific additions

An invocation may add instructions for what makes *that* batch unusual — a round type
under test, a spec rule that just changed, a known defect to watch for. Keep those to
the genuinely batch-specific; anything that turns out to apply to every batch belongs
in this file or in the spec, not re-typed into six prompts.
