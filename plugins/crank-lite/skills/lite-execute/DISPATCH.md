# Dispatch

Send each task to one standard-tier implementer, the standard model the Pre-flight lines name, with this message. The message points at the plan and never pastes from it: the implementer reads its own task section, the Global Constraints, and the grounding there. (per project decision: a message that pasted each task's full text, constraints, and grounding kept one run's orchestrator near 208k tokens of context across 173 requests, while a run that pointed at the task passed 12 of 12 tasks, 2026-12-02.)

```
Read <absolute path to this skill's IMPLEMENTER-BRIEF.md> and follow it.
Plan: <absolute path to the plan>
Task: <N>: read the plan's `Task <N>` section, its Stop if: line included
Files: <the paths the task touches, including the test file its check runs>
Check: <the task's check, per SKILL.md>
Global Constraints: <`in the plan` when the plan has that section, or none>
Grounding: <the path the plan's Grounding: header names, `the plan's Grounding section`, or none>
Prototype: <the Prototype: line that SKILL.md's Implement section routes to this task, with any block copied beneath it, or none>
Landed: <the commits this run has landed so far, or none>
Settled: <the route around the task's observed Stop if:, the diagnosed cause of its failing check, the ruling on a departure its last return named, or the files a stalled pass already changed, with the evidence, or none>
Vocabulary: <absolute path to this skill's VOCABULARY.md>
```

Done when no `<…>` slot remains.
