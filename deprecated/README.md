# Deprecated skills

These skills are no longer offered by the liva-toolbench marketplace. They stay here so you can read them or install one by hand.

| Skill | Was in | Use instead |
|---|---|---|
| `crank` | `crank` | `/crank-lite` |
| `crank-execute` | `crank` | `/lite-execute` |
| `crank-deepen` | `crank` | none |
| `crank-refine` | `crank` | none |
| `lite-deepen` | `crank-lite` | none |
| `effective-html` | `effective-html` | none |

They are frozen. The repo's gate no longer checks them, and their copies of shared reference files (`VOCABULARY.md`, `SUBAGENT-TIERS.md` and the rest) no longer track the canonicals in `plugins/`.

## Install one by hand

Each skill directory is self-contained: its `SKILL.md` links only files beside it. Copy the directory into a skills directory your harness reads:

```bash
# Claude Code, for every project
cp -R deprecated/skills/crank-deepen ~/.claude/skills/

# Claude Code, for one project
cp -R deprecated/skills/crank-deepen <project>/.claude/skills/

# Codex
cp -R deprecated/skills/crank-deepen ~/.agents/skills/
```

A skill installed this way is invoked by its bare name (`/crank-deepen`), not through a plugin namespace.

`crank` hands a finished plan to `/crank-execute`, and `crank-deepen` hands its brief to `/crank`, so install those three together if you want the old pipeline end to end.
