---
name: crank-review
description: Review a PR, commit range, uncommitted changes, or the whole repo into a short list of high-confidence findings, each independently validated.
disable-model-invocation: true
argument-hint: "[what to review] [optional focus, e.g. 'especially simplicity']"
---

# Review

## Goal

A short list of findings, each worth a senior engineer's fix. Four questions drive every finding, defined in [REVIEW-BRIEF.md](REVIEW-BRIEF.md):

1. **Does this code do what it says, clearly?**
2. **What can be deleted, consolidated, or refactored away?**
3. **What edge case slips through?**
4. **What can an attacker make it do?**

Precision over coverage. Each nit spends trust the real findings need.

## Hard Rules

- **High-confidence only.** A finding ships only after an independent validator tried to refute it and couldn't; "might be an issue" is not a finding.
- **Read-only.** Never edit, stage, commit, or otherwise mutate the tree; fixes are a separate, approved step after the report.
- **Subagents pull their own facts.** A dispatch carries pointers only: the brief's path, the BASE SHA, the diff command with any untracked-files list, and either the finder's lens or the validator's candidates (one, or several deletions), each given as `file:line` and the claim as the finder worded it, with its class phrase, search command, and sites when the finder returned a class, and its `pre-existing` mark when it carries one. Never add the rubric's text, a rule file's path or text, your characterization of the diff, or a defense of a finding: each subagent reads the rule files itself, as the brief's [_The repo's rules_](REVIEW-BRIEF.md) section tells it to.

## Flow

### 1. Scope the diff

From the argument, pin one BASE SHA and one diff command that you and every subagent run. Four shapes:

- **PR.** The diff from the merge-base with the PR's base branch, which is BASE, to the PR's head. Read the PR with the forge tool the project names, else `gh`. Ask before reviewing local commits the PR's head lacks. Also fetch the conversation and the inline threads for step 4, every thread tagged resolved or unresolved; on GitHub that state comes only from `gh api graphql`, at `repository.pullRequest.reviewThreads`.
- **Commit range or branch against main.** `git diff main...HEAD`, whose three dots diff against the merge-base so unrelated `main` commits stay out, or a given range like `A..B`.
- **Uncommitted.** `git diff HEAD` for staged and unstaged changes, plus the untracked files `git status --short` lists, read in full because `git diff` never shows them. The user's "branch with uncommitted changes" lands here; include it when uncommitted work is present.
- **Whole repo.** BASE is the empty tree, `git hash-object -t tree /dev/null`, and the diff command is `git diff <BASE> HEAD`, so every tracked file counts as added.

Capture the commit list once with `git log <BASE>..HEAD --oneline` for step 4's oscillation walk. If the target is genuinely ambiguous, with committed and uncommitted work both present, state which you're reviewing and why.

**Done when:** you have stated the BASE SHA, the exact diff command, the untracked-files list for an uncommitted target, and the commit list.

### 2. Find

Spawn one standard-tier finder per lens, each with the pointers **Subagents pull their own facts** lists. Default lenses:

- **Correctness and contract.** The brief's questions 1 and 3.
- **Simplicity and deletion.** The brief's question 2 and the sections it points to.
- **Security.** The brief's question 4. Security is a fourth question with its own finder, in place of security findings filed under question 1, because a leaked secret or an unpinned fetch answers none of the first three questions and the attacker's read is a different pass from the contract read.

A focus in the argument, such as "especially simplicity", weights the lenses, but a focus never suppresses a high-confidence correctness finding or a confirmed security finding; only a skip in the repo's `REVIEW.md` does.

**Done when:** every finder has returned, and candidates that repeat a claim or name the same class are folded into one carrying the union of their sites. Two candidates name the same class when one class search finds both mistakes.

### 3. Validate

Spawn standard-tier validators with the pointers **Subagents pull their own facts** lists. A correctness or security candidate gets one validator. Deletion candidates (question 2) share validators, up to four each with neighboring files together, because reading the brief outweighs one small check. Launch every validator at once. Each tries to **refute** each candidate it holds on the defaults in the brief's [_If you are a validator_](REVIEW-BRIEF.md) section, with a verdict apiece; only a code-grounded CONFIRMED survives. Only the sites a class candidate's validator confirms reach the report.

**Done when:** every candidate carries a CONFIRMED or REFUTED verdict with its evidence, and every site a class candidate listed is confirmed or dropped.

### 4. Reconcile against prior review

- **Commits: oscillation.** Walk the commit list from step 1 and flag any change in this diff that **reverses a recent prior commit**: a value flipped back, a guard an earlier commit added now removed, a fix undone. Confirm each pair by reading both commits with `git show <sha>`, not by message alone. Report each reversal as its own warning, a settled decision reopened, and offer to record the decision in an ADR. A reversal of a decision an earlier PR thread settled goes under the same warning, named by the decision in place of a SHA pair, with no commit pair to confirm.

- **PR threads (PR target only).** Read the prior review fetched in step 1 and disposition each thread by its state:
  - **Resolved.** Settled: note it resolved, leave it closed, and drop any surviving finding it covers.
  - **Unresolved.** Drop a surviving finding that **echoes** a point it raised or **reverses** a decision it settled. The only exception to keep or add is a **critical or blocking comment the current diff still hasn't addressed** and has ignored unintentionally: verify it against the diff and surface it under question 1.
  - **Either state.** A **bug the diff newly introduced**, including one introduced while answering a comment, is never settled. Surface it as a finder's catch, not a reopened thread.

**Done when:** you have confirmed every reversal against both commits and, for a PR, closed, pruned, or surfaced every thread.

### 5. Report

Render the review in this shape. A finding a senior engineer would hold the merge for goes under Fix before merge; a confirmed finding that can wait goes under Cleanups. The Refuted list shows the reader what validation and the PR threads removed:

```markdown
## Review — <target>

### Fix before merge (<n>)
1. `<file:line>` — <what's wrong> · _<contract | deletion | edge | security>_ · **fix:** <smallest fix>
   - class: <the mistake in one phrase> · search: `<the class search>`
   - sites: `<file:line>`, `<file:line>`
   <!-- the class and sites lines only on a class finding, listing every confirmed site -->
   <!-- a security finding names both anchors: its cause and where it lands -->
   <!-- tie a deletion finding to the deletion test or the code-judo move -->
<!-- if none: "None." -->

### Cleanups (<n>)
- `<file:line>` — <what's wrong> · _<tag as above>_ · **fix:** <smallest fix>
   <!-- the same class and sites lines apply; if none: "None." -->

### Pre-existing (<n>)
- `<file:line>` — <what's wrong> · _<contract | deletion | edge | security>_
<!-- each CONFIRMED candidate marked `pre-existing`: a defect the diff did not introduce, outside the Fix before merge and Cleanups counts; if none: "None."; omit this section for a whole-repo review -->

### Oscillation
- `<sha>` reversed by `<sha>`: <settled decision the diff reopens>. Offer an ADR.
<!-- if none: "None." -->

### Refuted (<n>)
- `<file:line>` — <why the validator killed it, or "already covered in PR thread">
```

Then offer to fix the surviving findings here or plan them; a class finding's fix covers every site it lists.

**Done when:** the report is rendered in this shape and the handoff is offered.

## References

### Subagents

Finders and validators run at the **standard** tier; resolve it per [SUBAGENT-TIERS.md](SUBAGENT-TIERS.md). Dispatch each one even on a small diff, because a fresh context that never saw your read of the diff is what makes validation independent. Step 4's oscillation walk and thread read are factual reads, not independent judgments, so they stay on the main thread.
