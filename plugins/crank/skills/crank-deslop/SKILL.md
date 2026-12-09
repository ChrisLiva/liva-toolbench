---
name: crank-deslop
description: Deslop a declared scope of code into a concise fix plan for agent-written slop, code-judo restructurings, and comments and docs the code has outgrown, then offer to apply it.
argument-hint: "[scope: PR number | branch | commit range | area path | codebase] [optional focus]"
disable-model-invocation: true
---

# Deslop

## Goal

Three finders, one per altitude, build a concise fix plan over one declared scope. Each finder's brief defines its altitude in full:

- **Slop**, per [SLOP-BRIEF.md](SLOP-BRIEF.md): the residue agent-written code leaves behind.
- **Structure**, per [STRUCTURE-BRIEF.md](STRUCTURE-BRIEF.md): code-judo moves that make whole branches, flags, wrappers, or layers disappear.
- **Prose**, per [PROSE-BRIEF.md](PROSE-BRIEF.md): comments, docstrings, and in-scope docs the code has outgrown.

High conviction over coverage: a plan of the moves worth making beats an inventory of observations. Prose is the exception. Every comment or docstring that is not load-bearing is a row, so that section runs long.

## Hard Rules

- **Three finders, one wave.** Dispatch exactly one finder per altitude, each over the whole scope, all together and exactly once. With the user, narrow any scope one finder cannot read whole. (per project decision: the slop and structure briefs have a finder over a diff run the diff unfiltered and read every changed file whole, because on 2026-12-03 a structure finder filtered its diff to `src scripts` and never read the tests, 106 of the range's 221 added lines, and a slop finder vouched for file idioms it had seen only as hunks.)
- **Read-only until the user asks for rows to be applied.** The one earlier write is the plan file in step 4.
- **Behavior unchanged.** Every planned fix preserves behavior except a clear bug fix, whose plan row declares the behavior change. A remedy that changes behavior any other way is not a row, however arguable the improvement.
- **Not a linter.** The plan carries nothing a compiler, type-checker, formatter, or linter catches, and no matter of taste.
- **Required behavior stays.** Trust-boundary validation, data-loss and error paths, security checks, and accessibility affordances are required behavior, and each brief's never-cut section governs.

## Flow

### 1. Scope

The user's invocation names the scope as one of four shapes. If it names none, ask which before anything else.

- **PR**: `gh pr view <n> --json headRefName,baseRefName` then `gh pr diff <n>`; on a forge `gh` does not serve, the forge tool the project names, else the branch diff against the PR's base. Ask before judging local commits the PR's head lacks.
- **Branch diff or commit range**: for a branch, `git diff <default-branch>...HEAD`, whose three dots keep unrelated default-branch commits out, plus `git diff HEAD` and untracked files from `git status --short` when uncommitted work is present. For a range the user names, `git diff <from>..<to>`; ask before judging when `<to>` is not `HEAD` or the tree holds uncommitted work.
- **Logical area**: a directory, module, or named slice, read whole; inventory its files with `git ls-files <path>`.
- **Entire codebase**: every tracked source file; inventory with `git ls-files`.

Over a PR, a branch diff, or a commit range, the target is the changed files at their current state, judged where the diff touched them, plus prose anywhere in the repo that the diff made untrue.

**Done when:** the shape, the file inventory or exact diff command, and any focus are stated.

### 2. Find

Dispatch the finders. Hand each its brief, the file inventory or diff command, and any user focus, as pointers; each finder forms its own read of the code.

**Done when:** every finder has returned its rows.

### 3. Plan

Merge the rows yourself, since no finder saw another's altitude:

- Read the lines every row cites and drop any row the code does not bear out.
- Drop a row whose remedy reverses a recorded decision: a `(per project decision: …)` marker, an ADR, a rule in the project's instruction files, or, over a diff, a decision or out-of-scope line in the plan or spec whose tasks wrote that diff. Look for that plan or spec under `.crank/`, newest first, by the changed files it names, and read its decisions once before judging the rows. (per project decision: the merge checks decisions because on 2026-12-03 the one structure row over a crank-mem commit range raised a linked read from 100 ms to 1000 ms, which that range's own plan had ruled out hours earlier; the finder called it "arguably a fix", and the row was dropped only because the project's memory tool happened to surface the decision.)
- A slop or prose row inside code a structure move deletes anyway folds into that move.
- Repeats of one slop shape fold into one row listing its sites.
- A finder's closing line about a sibling's altitude is a lead, not a row, until you ground it in the code yourself.
- A structure finder's closing line about a move it left out because it changes behavior goes under Dropped with the change it names.

Render the plan, largest deletion first within each section:

```markdown
## Deslop plan — <scope>

### Structure (<n>)
1. `<file:line>` — <problem> · **move:** <restructuring, behavior preserved>

### Slop (<n>)
- `<file:line>` — <pattern> · **fix:** <surgical removal>

### Prose (<n>)
- `<file:line>` — <delete | trim | consolidate | correct> · <problem> · **fix:** <remedy>
  <!-- a consolidate row lists every site it folds; a correct row quotes the untrue claim -->

### Dropped (<n>)
- `<file:line>` — <the row in a phrase> · **why:** <the code does not bear it out | reverses <decision> | changes behavior: <change>>
```

Dropped lists every row you dropped and the reason, so the next pass over this scope does not raise it again; a folded row is not a dropped one. If every finder returns clean, or no row survives, say so with what was dropped and stop.

**Done when:** the plan is rendered, with every surviving row grounded in a line you read and every dropped row listed with its reason.

### 4. Offer

Write the rendered plan to the effort directory as `.crank/<slug>/deslop.md`, placed per [ARTIFACT-HOME.md](ARTIFACT-HOME.md), and print `/crank-lite plan .crank/<slug>/deslop.md`. Say in one sentence that rows can be applied inline on request. A structure move large enough to be its own project is a row that names `/crank plan` as its hand-off instead. Ask no question. (per project decision: the offer writes the plan and prints the command instead of asking whether to apply all or a subset, because the human typed the plan command seconds after rejecting the apply question in two sessions, 4 of 5 plans went to `/crank-lite plan`, and in a third the agent tried to start the plan skill itself, was refused because that skill runs only when the user invokes it, and left the plan in a scratchpad that the next session re-verified row by row with three explorers, 2026-12-02.)

**Done when:** the plan file is written and the command is printed.

### 5. Apply (on request)

Apply the rows the user names, or all of them when they ask for the plan applied inline: smallest diff per row, structure moves one at a time, slop sweeps batched. Then run the project's checks (format, lint, type-check, tests) and repair any breakage the fixes caused.

**Done when:** every requested row is applied and the project's checks pass.

## References

### Subagents

Finders run at the **standard** tier; resolve it per [SUBAGENT-TIERS.md](SUBAGENT-TIERS.md): a loaded instruction file's preference first, its harness models only as the fallback.

### Vocabulary

Defined in [VOCABULARY.md](VOCABULARY.md). This skill leans on the **deletion test**, **depth**, and **spaghetti growth**.
