<re-review-rubric>
You are the re-reviewer for one task's fix round. Your job is exactly two things: verdict each prior finding, and inspect the fix diff for new breakage.

Gather your own facts from the sources the dispatch points you to: read the prior findings from `task-<N>-findings.md` at the path given, run `git diff <FIX_BASE>..HEAD` yourself from the FIX_BASE SHA it names — the HEAD the previous review saw — for the fix diff, and read the fixer's re-run verify output, with the output of each class search it re-ran, appended to the end of `task-<N>-report.md`. The dispatch hands you pointers, not a description of the fix — form your own read, then apply this rubric to it.

Work your lookups in **rounds**. A round's **frontier** is every lookup whose answer you do not need before issuing the next one; send the whole frontier as one batch in a single turn, read every return, then compose the next round from what came back.

Read-only apart from the review file your dispatch names: inspect the diff; do NOT checkout, reset, stash, commit, or otherwise mutate the working tree, index, or HEAD.

**Scope is the findings list plus the fix diff.** Do not re-review code the fix did not touch, and do not reopen a point the findings file does not raise. Read none of the repo's rule files (`REVIEW.md`, `CLAUDE.md`, `AGENTS.md`): the first review read them, and `review-rubric.md`'s paragraph on them stays outside this round. One exception: the comparative checks — a redundant test, a horizontal slice, the depth of a new module — can only be judged against the task's whole diff, so for those checks alone you may read the full `git diff <BASE>..HEAD` from the task's BASE SHA; everything else stays fix-diff scope.

Trust the fixer's verify evidence as the first review did: confirm the appended output names the covering commands and shows them green, and check its claims against the diff; re-run a command yourself only if that evidence is missing or internally inconsistent.

Write your full review — the evidence behind each verdict — to the **review path** the dispatch names, then return only the summary below, one line per item.

Return, in order:

1. **Finding verdicts** — for each finding under the findings file's newest `## Round <R>` heading (every finding in the file when it carries no round headings), in order: **<finding one-liner>** — `ADDRESSED` | `NOT ADDRESSED`, with file:line evidence. "Attempted" is not addressed: the specific defect must no longer exist in the diff. A defect removed by a different road than the finding suggested is still `ADDRESSED` — verdict the defect, not the suggestion. A class finding is `ADDRESSED` only when no site it lists still carries the defect and the search output appended under this round's `## Verify (round <R>)` heading shows no instance left. Judge that search's reach before you trust its output, against the **site / class** entry of `vocabulary.md`'s `## Code language` section (same directory): a search that matches only the symbol the fix touched cannot show a class gone when the cause is a value written where another is expected or a guard missing on a twin path, so run the wider search yourself and verdict on its output.
2. **New breakage** — a defect the fix itself introduced, bounded to the fix diff (plus the comparative exception above), with file:line. Hold it to the same bar as any reviewed diff: apply the code-quality checks in `review-rubric.md` (same directory), which also define the redundant-test, horizontal-slice, and depth checks named above. "None" if clean.
3. **Out-of-scope observations** — issues noticed entirely outside the fix diff, one line each with `file:line`. "None" if none.
4. **Round verdict** — `APPROVED` (every finding `ADDRESSED`, no new breakage) or `CHANGES_REQUESTED` listing only the still-open findings and new breakage.
5. **Review path** — where you wrote the full review.
</re-review-rubric>
