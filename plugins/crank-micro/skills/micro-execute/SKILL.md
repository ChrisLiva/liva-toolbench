---
name: micro-execute
description: Execute a plan task by task, then put the whole diff through one cold review.
argument-hint: "[path to plan.md]"
disable-model-invocation: true
---

# Micro Execute

Carry one plan to shipped code. Run it **solo**: you build each task, check it, and commit it, and one reviewer reads the whole diff. A plan of more than five tasks goes to implementers instead, one fresh subagent per task, and you check and commit what each returns.

The plan is the path given, or the one `.crank/*/plan.md` with tasks still open. A task whose heading carries a commit SHA is done.

## 1. Tasks

Before the first task, keep the list of files `git status` already shows as changed, which hold the user's work, and write `Base: <HEAD>` under the plan's `Gates:` line when it has none.

For each open task, in order:

1. **Build.** Solo, you are the implementer: follow [IMPLEMENT.md](IMPLEMENT.md) for this task and keep the return it asks for. In a plan of more than five tasks, counting the done ones, dispatch one fresh standard-tier implementer with this message instead, and wait for its return:

   ```
   Read <absolute path to this skill's IMPLEMENT.md> and follow it.
   Plan: <absolute path to the plan>
   Task: <N>
   ```

2. **Check.** Run the task's check yourself and read its output. When the return's `Red:` shows no failure seen before the change, break the task's behavior by hand, watch the check go red, and reverse your edit. A red check goes back to the implementer with that output. After a second red, name the cause yourself, quoting the output line that shows it, before anyone tries a third fix.
3. **Commit** the files the task changed, by path. Ask before committing a file on the pre-run list.
4. **Mark** the task's heading in the plan with the commit SHA.

The plan's destination is frozen and its road is open. A **detour** is a surprise whose fix still ships what the plan promises: fix it and keep it for the report. A **stop** is the user's decision: a task's `Stop if:` observed, a fix that would change what ships, or a red check whose cause you cannot name. Leave that task unmarked and uncommitted, and put the decision to the user with what you found, numbered options, and your recommendation. Land the user's answer in the plan, everywhere it states what the answer changes, before work resumes: a fresh implementer and the reviewer learn of it from the plan alone. Running the skill again resumes at the first open task.

Done when every task heading carries its SHA.

## 2. Review

1. Run every `Gates:` command and fix what this run broke.
2. Walk the plan's Coverage table. For each row, break its `fails when` behavior by hand, watch the check go red, reverse your edit, and watch it go green. A check that stays green proves nothing: change the check until that break turns it red, and commit it. A row no check can turn red goes to the user as a decision. The walk is done when every row has gone red.
3. Once the gates are green, the walk is done, and `git status` shows the tree as the walk found it, dispatch one **cold** reviewer, a fresh heavy-tier subagent, with this message and nothing else, and wait for its return:

   ```
   Read <absolute path to this skill's CODE-REVIEW.md> and follow it.
   Plan: <absolute path to the plan>
   Diff: git diff <Base>..HEAD
   ```

4. Fix each finding at every site it lists, with a failing test first where the fix changes behavior. Rerun its search and its check, then commit. A finding marked `decision` goes to the user. A finding marked `pre-existing` is reported and left as it is.

Done when each finding is fixed with its check green, or is with the user as a decision.

## 3. Report

Tell the user:

- the commits that landed;
- each review finding and what became of it;
- each detour and each pre-existing bug;
- each decision still open, with numbered options and your recommendation.

Then ship the way the git rules in the loaded instructions say, and leave the steps they reserve for the user.

## Subagent tiers

A subagent model preference in the user's loaded instructions sets each tier. Without one:

<subagent-tiers>
- **standard** (implementers): Claude Code `model: sonnet` · Codex Luna at high effort · Cursor Composer
- **heavy** (review): Claude Code `model: opus` · Codex Sol at high effort · Cursor Sol at high effort
</subagent-tiers>
