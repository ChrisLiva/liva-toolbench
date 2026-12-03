# Interview

How every crank-lite phase interviews the user.

## Interview

Map what's open as a decision tree. Its **frontier** is every question whose prerequisites are settled.

### Destination first

When the phase's incoming artifact states no destination, meaning the problem and what "done" looks like, settle it before anything else: one or two lines in the user's terms, sent alone as the first round and confirmed by the user. Every later question, approach, and cut orients to it.

### Round loop

- **Starts when:** the phase file reaches its first question round.
- **Each pass** is one round, and the user receives one grounded round per turn:
  1. **Look up.** **Facts are yours; decisions are the user's.** If a *fact* can be found in the codebase or docs, dispatch a standard-tier subagent (Subagent tiers) rather than asking, and send the round's lookups as one parallel batch.
  2. **Wait on the lookup batch.** The batch is a **blocking call**: wait on it with the harness's blocking wait, or end your turn at it when the harness resumes you with a completion notification; a wait that times out is no return, so wait again.
  3. **Fold in.** Compose the round only after every lookup has returned, each finding folded into the recommendation it informs, some questions retired outright by what came back. A finding that carries an anchor or a command's output is also banked as an entry in the artifact's Grounding section ([ARTIFACT-HOME.md](ARTIFACT-HOME.md) → Grounding); having evidence is the trigger, not a forecast of downstream reliance.
  4. **Ask the frontier** in plain chat prose, since prose shows your reasoning and the trade-off and leaves room for follow-up. A question that depends on one still open in this round waits for a later round.
     - **Numbered**: each question with more than one defensible answer, formatted `❓ **Q1: <title>** <body>`, with your recommended answer on its own `➡️` line beneath. Offer discrete options when the choice is between them, never as a neutral menu; your pick still leads. A glossary entry or ADR question is always numbered, since only the user's yes writes one.
     - **Defaults, unless you object**: each question with one defensible answer, such as a plan from a review covering all its confirmed findings, listed under that heading after the numbered questions, one line each giving the answer you will take. The defaults the user does not object to are settled with the round's answers. A round of defaults alone is not sent: they ride the next round with a numbered question, or the readback.
     - Where the choice is between a spot fix and the root fix, the recommendation leads with the root fix and states its cost.

     (per project decision: a round numbers only real decisions and lists the rest as defaults, because 86 of 197 typed messages in two weeks were a bare "agreed", "done", "1", or "continue", and review-sourced fix plans asked 41 questions to get 2 overrides, 2026-12-02.)
  5. **Wait for the user's answers**, then recompute the frontier from them; a resolved decision doesn't reopen in a later round.
- **Ends when:** the frontier is empty, every branch visited and nothing left silently assumed.
- **Escalate when:** never; a hedge or a "we'll see" is not a resolution, so its question stays on the frontier.

### Domain docs

Read [DOMAIN-DOCS.md](DOMAIN-DOCS.md) with this file. The rounds challenge the user's terms against the repo's glossary, and each glossary entry or ADR an answer earns goes to the user as a question riding the next round that carries another question, or the readback.

## Subagent tiers

Resolve the tiers once per run and reuse the mapping at every dispatch:

1. A subagent model preference stated in the user instructions already loaded this session (user- and project-level `CLAUDE.md` / `AGENTS.md`) is binding: map the tiers onto it, even when it names a weaker model than a fallback below.
2. Otherwise, use this fallback:

<subagent-tiers>
- **standard** fallback (exploration and codebase lookups): Claude Code `model: sonnet` · Codex Luna at high effort · Cursor Composer
- **heavy** fallback (adversarial review): Claude Code `model: opus` · Codex Sol at high effort · Cursor Sol at high effort
</subagent-tiers>
