# Grilling protocol

How to walk open decisions to ground with the user; each skill's flow says *what* to grill and when.

Map what's open as a **decision tree**, each decision branching into the ones that hang off it, and work it in **rounds**. The **frontier** is every question whose prerequisites are settled, askable *now* without guessing at answers.

- **Share the agenda first.** Before resolving anything, fan out: write the tree down as a short agenda, one line per consequential decision you can already name, and share it with the user, bare or atop the first round. It lets the user reorder or strike items and shows what's left. Keep it live: add decisions that answers surface, strike ones they moot.
- **Ask the whole frontier in one round**, in plain chat prose (not a structured-question UI). Number only a question with more than one defensible answer, in this fixed shape so the user can answer by number:

  ```
  ❓ **Q1: <title>** <the question; prose, or discrete options when the choice is genuinely between them>

  ➡️ <your recommended answer and the trade-off it accepts>
  ```

  Options are never a neutral menu: every question leads with your pick. A glossary entry or ADR question is always numbered, since only the user's yes writes one.

  List each question with one defensible answer, such as a plan from a review covering all its confirmed findings, under a **Defaults, unless you object** heading after the numbered ones, one line each giving the answer you will take; those the user does not object to are settled with the round's answers. A round of defaults alone is not sent: they ride the next round with a numbered question, or the readback. (per project decision: a round numbers only real decisions and lists the rest as defaults, because 86 of 197 typed messages in two weeks were a bare "agreed", "done", "1", or "continue", and review-sourced fix plans asked 41 questions to get 2 overrides, 2026-12-02.)
- **Lead with the root fix.** Where the choice is between a spot fix and the root fix, the recommendation leads with the root fix and states its cost.
- **Recompute between rounds.** Wait for the answers, recompute the frontier, then ask it.
- **Facts are yours; decisions are the user's.** The user owns intent, priorities, preferences, external context, and the trade-off only they can tip; the codebase owns what its chosen idiom dictates, so if grounding found the surface, follow it. Settle what the codebase, current docs, or a search can answer yourself or through a **standard**-tier subagent per [SUBAGENT-TIERS.md](SUBAGENT-TIERS.md) → Dispatch or main thread. Lookups precede questions, and the effort's grounding file precedes lookups where one exists ([ARTIFACT-HOME.md](ARTIFACT-HOME.md) → Grounding): a covered lookup becomes a confirm at its cited evidence, and a return carrying an anchor or a command's output is banked there. Before a lookup that would reconstruct a fact from code, data, or history, such as reverse-engineering a cost model or a file format, ask whether a primary source states it (a doc, a spec, a config, or a person), and let the lookup wait for that answer. Send the round's lookups as one parallel batch, a blocking call — compose the round only after every lookup returns, folding each finding into the recommendation it informs and retiring the questions it answers.
- **Keep the domain docs.** Challenge the user's terms against the repo's glossary, and put each glossary entry or ADR an answer earns to the user as a question riding the next round that carries another question, or the readback, per [DOMAIN-DOCS.md](DOMAIN-DOCS.md), read with this file.
- **Settled means settled.** A resolution is an answer the user commits to. On a hedge or a "we'll see", re-ask in your next message narrowed to two named options with your pick beside them; if the hedge survives, the question stays on the agenda and opens the next round, unbanked.

The grill is done when the frontier is empty — every branch visited, nothing left silently assumed.
