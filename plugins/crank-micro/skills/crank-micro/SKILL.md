---
name: crank-micro
description: One relentless interview, then a reviewed plan a fresh agent can execute.
argument-hint: "[idea, bug, or path to notes]"
disable-model-invocation: true
---

# Crank Micro

Take the user's ask from idea to a reviewed plan: one interview, then synthesis.

## 1. Interview

Interview the user relentlessly, as deep as the ask needs: its shape while that is open, then its behavior, then how to build it. Map what is open as a **design tree**. Its **frontier** is every decision whose prerequisites are settled.

**Destination first.** Send your reading of the problem and what "done" looks like, in two lines, with the **reach** question beneath them and nothing else:

```
❓ **Reach:** how far should this plan go? Pick one.
1. **Targeted**: <the smallest change that gets to done, in this ask's terms>
2. **Comprehensive**: <the wider problem this ask is one case of, which you would survey before the first design question>
```

Have the user confirm the destination and pick the reach, which stays open until they name one. Every later question orients to both.

On **comprehensive**, the first round opens on the approach. Sweep the code for the wider problem and everything it touches, then ask Q1 as two or three **approaches**, each optimizing for a different thing, each with the "done" it reaches and what it costs. The approach the user picks becomes the destination. From Q1 on, each ➡️ is the answer that serves the destination most fully.

Then work the frontier in **rounds**, one round per turn:

- **Facts are yours.** Find in the code and docs whatever lives there, by standard-tier subagent when it takes a sweep, and fold each finding into the question it informs before the round goes out. Run it, don't recall: what the plan will lean on from a tool, flag, or library comes from running it once.
- **Decisions are the user's.** Number each question that has more than one defensible answer, word it for a reader who has not read the code, and word it so "yes" accepts your recommendation:

  ```
  ❓ **Q1: <title>** <the question and its trade-off>
  ➡️ <your recommended answer>
  ```

- **Defaults ride along.** A question with one defensible answer is a line under "Defaults, unless you object", beneath the numbered questions.
- A question that hangs on one still open waits for a later round.
- A question the user says they could not follow is still open, whatever answer came with it: ask it again by what each option changes for them, and wait for that answer.

Use the repo's glossary terms and respect its ADRs. Suggest, as a numbered question in its round:

- a **prototype**, when the question is how something should look, behave, or read. On a yes, follow [PROTOTYPE.md](PROTOTYPE.md).
- a **glossary entry**, when a word the user uses conflicts with the glossary or the code, or carries two meanings. The question shows the entry, shaped by [DOMAIN.md](DOMAIN.md), and a yes writes it.
- an **ADR**, when an answer is hard to reverse, surprising without context, and a real trade-off. The question shows the ADR, shaped by [DOMAIN.md](DOMAIN.md), and a yes writes it.

The last round carries the **failure catalogue**, walked against the design: absence, permissions, staleness, destruction, limits, interruption (concurrency, retry, a crash midway), trust boundary. It shows one line per item, each ending as a fact with its source, a numbered question, or an acceptance criterion.

Done when the frontier is empty: every branch visited, nothing silently assumed. A hedge is an open question, so it stays on the frontier.

## 2. Plan

Synthesize what the interview settled into `.crank/<slug>/plan.md` at the repo root, creating `.crank/.gitignore` holding `*` when it is missing.

<plan-template>

# <Title>

Gates: <the repo's exact lint, type-check, and test commands>

## Goal

The destination, as the user confirmed it.

## Decisions

Each decision the interview settled, one line with its why, then what is out of scope.

## Acceptance criteria

Numbered. Each is observable from outside the code.

## Tasks

### Task 1: <title>

- **Files:** <paths>
- **Build:** <the behavior this task makes work>
- **Model after:** <an existing file or test>
- **Check:** <exact command> → <the reading that passes>
- **Stop if:** <what the executor would see>, only on a task resting on a fact you could not confirm

## Coverage

| criterion | task | check | fails when |
| --- | --- | --- | --- |

</plan-template>

Tasks are **tracer bullets**: each a thin vertical slice through every layer it touches, verifiable on its own, with any prefactoring first. Write each for the **weakest executor**, an agent that starts cold with that one task's text and the repo: state the behavior and each decision the code cannot tell it, and leave the code to it.

Coverage holds one row per acceptance criterion. `fails when` names the behavior whose removal turns that check red.

A decision you meet while writing reopens the interview: ask it as a round, and write on once it is answered.

Done when every criterion has its row and every task stands alone.

## 3. Review

Dispatch one **cold** reviewer: a fresh heavy-tier subagent, handed [PLAN-REVIEW.md](PLAN-REVIEW.md) and the plan by absolute path and nothing else. Wait for its return, then land each finding's edit in the plan. For a finding marked `decision`, land the option you recommend and carry it into the readback beside the option it beat.

## 4. Readback

Read the plan back in one message, as items the user could strike or amend:

1. what the review changed, and each decision it left;
2. the decisions, criteria, and tasks, one line each;
3. the next step: `/micro-execute .crank/<slug>/plan.md`, in a fresh session.

A reply with changes lands in the plan everywhere it states the item, then the readback's ending repeats.

## Subagent tiers

A subagent model preference in the user's loaded instructions sets each tier. Without one:

<subagent-tiers>
- **standard** (lookups): Claude Code `model: sonnet` · Codex Luna at high effort · Cursor Composer
- **heavy** (review): Claude Code `model: opus` · Codex Sol at high effort · Cursor Sol at high effort
</subagent-tiers>
