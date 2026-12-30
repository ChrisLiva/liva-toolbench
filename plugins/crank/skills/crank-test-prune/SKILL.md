---
name: crank-test-prune
description: Prune a test suite for utility — verdict every test KEEP, DELETE, REFACTOR, or MERGE so only behavior-pinning tests survive.
argument-hint: "[scope, default: the whole test tree]"
disable-model-invocation: true
---

# Test Prune

Read [TEST-PRUNE.md](TEST-PRUNE.md) and follow it, with the argument as its scope.

## References

### Subagents

This skill spawns verdict subagents at the **standard** tier — resolve it per [SUBAGENT-TIERS.md](SUBAGENT-TIERS.md).

### Vocabulary

[VOCABULARY.md](VOCABULARY.md) defines the terms TEST-PRUNE.md's verdicts lean on.
