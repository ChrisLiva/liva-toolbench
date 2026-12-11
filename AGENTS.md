# AGENTS.md — liva-toolbench

This repo is a **plugin marketplace and development sandbox** for Claude Code and Codex. Each subdirectory under `plugins/` is a self-contained plugin you can install via the marketplace catalogs or load directly for fast iteration.

When working in this repo, you are usually creating, editing, or testing plugin components. Optimize for fast feedback (`--plugin-dir` + `/reload-plugins` for Claude Code; reinstall from the local Codex marketplace after manifest/version changes). There is no `hello-world/` reference plugin anymore; use the existing plugin nearest your task as the reference (`crank-lite` for the full cross-harness workflow, `crank-micro` for a small multi-skill plugin, `crank-wizard` for a single-skill plugin that ships a compilable code template, `crank-health` for a skill that ships a script its steps run, `agent-effort` for a Claude Code mod written as function hooks, `crank-pilot` for a plugin that ships a command on PATH with its own tests).

---

## Repo layout

```
.
├── .claude-plugin/
│   └── marketplace.json          # Claude Code marketplace catalog
├── .agents/
│   └── plugins/marketplace.json  # Codex local marketplace index
├── package.json                  # private; pins jsdom for crank-pilot's page tests and its JS dev tools under pnpm (`pnpm install --frozen-lockfile`)
├── pnpm-lock.yaml                # the lock `pnpm install --frozen-lockfile` installs from
├── knip.json                     # knip's entries and ignores, scoped to plugins/crank-pilot/ (knip runs only beside a package.json)
├── .fallowrc.json                # fallow's config for plugins/crank-pilot/ (crank-health reads only a repo-root config)
├── .git-blame-ignore-revs        # the reformat commits `git blame` skips
├── scripts/
│   ├── check-reviewer-briefs.py  # the repo's gate (see The repo's gate)
│   ├── measure-review-cost.py    # how a review thread spent its turns
│   ├── skill-eval.sh             # NVIDIA SkillEvaluator scan of the skills (not a gate)
│   ├── skill-eval-tier3.sh       # SkillEvaluator live run of one skill on the Claude subscription
│   ├── skillevaluator-oauth.patch # lets SkillEvaluator 1.0.1 run Claude Code on a subscription token
│   ├── claude_chat_shim.py       # OpenAI chat endpoint backed by `claude -p`, for Tier 3's case writer and judge
│   ├── fixtures/                 # the measurement's oracle transcripts
│   ├── smoke/sandboxed_claude.py # starts every headless session inside the OS sandbox
│   ├── smoke/lite-execute/       # headless smoke harness for lite-execute
│   └── smoke/crank-lite/         # headless smoke harness for crank-lite's phases
├── deprecated/
│   ├── README.md                 # how to install a deprecated skill by hand
│   └── skills/<name>/            # retired skills, frozen and ungated (see Deprecated skills)
├── tools/
│   └── claude-effort/            # TUI for the effort and auto-compact keys in ~/.claude/settings.json (not a plugin)
└── plugins/
    └── <plugin-name>/
        ├── .claude-plugin/
        │   └── plugin.json        # Claude manifest (only file inside .claude-plugin/)
        ├── .codex-plugin/
        │   └── plugin.json        # Codex manifest for cross-harness plugins
        ├── skills/<name>/
        │   ├── SKILL.md             # shared skill instructions + frontmatter
        │   └── agents/openai.yaml   # Codex skill UI/invocation metadata
        ├── commands/<name>.md     # legacy slash commands (skills are preferred)
        ├── agents/<name>.md       # Claude Code subagent definitions
        ├── hooks/hooks.json       # event hooks
        ├── .mcp.json              # MCP server configs
        ├── .lsp.json              # LSP server configs
        ├── monitors/monitors.json # background monitors
        ├── bin/                   # executables added to PATH while plugin is enabled
        ├── settings.json          # default settings (only `agent` and `subagentStatusLine` keys)
        └── scripts/               # arbitrary helper scripts (referenced via ${CLAUDE_PLUGIN_ROOT})
```

The skill plugins (`crank`, `crank-lite`, `crank-micro`, `crank-wizard`) ship as cross-harness plugins and contain manifests plus `skills/`. `crank-micro` is the from-zero rewrite of crank-lite in two skills: `crank-micro` runs one interview, then writes a plan and has it reviewed once, and `micro-execute` builds that plan task by task and has the whole diff reviewed once. A rule joins either only when a transcript shows the behavior missing, the rules a plan and a diff are held to live only in `PLAN-REVIEW.md` and `CODE-REVIEW.md`, and the gate resolves its pointers but lists none of its files in `SITES` or the literal maps (docs/adr/0008-crank-micro-earns-each-rule-from-a-transcript.md). The mod `agent-effort` is Claude-only because Claude Code alone runs function hooks, so it has no `.codex-plugin/` manifest and no Codex index entry. Its `hooks/hooks.json` names one hooks module under `modules` (`hooks/register.tsx`), `types/index.d.ts` declares the `$.state` values it keeps, and `tests/` holds the tests `claude plugin test plugins/<name>` runs; `claude plugin validate plugins/<name>` checks the module the way the engine loads it. The engine writes `.claude-plugin/types/` and `tsconfig.json` into the plugin folder on each load, and git ignores both. `living-la-liva-loca` is Claude-only because its one skill names Claude's models and sets `model` and `effort` on each subagent dispatch, so it has no `.codex-plugin/` manifest and no Codex index entry. `crank-pilot` is Claude-only because a plugin's `bin/` reaches PATH only in Claude Code, so it has no `.codex-plugin/` manifest and no Codex index entry; it is tested with `python3 -m unittest discover -s plugins/crank-pilot/tests`, and its page with `pnpm install --frozen-lockfile` once, then `node --import ./plugins/crank-pilot/tests/page/hooks.js --test --test-force-exit plugins/crank-pilot/tests/page/*.test.js`. Its lint, format, type, dead-code and complexity tools are pinned dev dependencies installed once each: `pnpm install --frozen-lockfile` at the repo root for the JS tools, `uv sync --locked` in `plugins/crank-pilot` for the Python ones (ruff, pyright, vulture, complexipy in `.venv/`, versions in `pyproject.toml` and `uv.lock`); the plugin holds no `package.json` and no JS lockfile. In `crank-pilot`, a fact or a behavior two modules need has one home that both import: the page's send, refusal handling, and draft debounce live in `page/app.js`'s context, its DOM helpers in `page/dom.js`, the accepted image extensions in `pilot/store.py` → `IMAGE_TYPES`, and the command's request to the server in `pilot/cli.py` → `call` (the final review of 2026-11-22 found each one built two or three times by separate tasks). `crank-pilot`'s validation turns every failed read of an effort file, `OSError` and `UnicodeDecodeError` alike, into a problem line, so `show` exits 2 for a file the agent can fix and never 1 with a traceback (pilot-review-fixes found two unguarded reads in `pilot/validate.py`, 2026-11-22). After hand-reverting a mutation in a crank-pilot module, delete `plugins/crank-pilot/**/__pycache__` before the green run: a revert that keeps the file's size within the same second leaves a stale `.pyc` that Python reuses (pilot-review-fixes Task 1, 2026-11-22). A mutation survey of `pilot/validate.py` → `_answer` finds its "must be an object" return surviving every test: its one caller `_answers` passes only dicts, so that flip is equivalent, not a missing test (pilot-static-tooling Task 7, 2026-11-23). A test that writes the store's heartbeat file before its first `show` tests nothing, because the server that `show` starts deletes it on start (`pilot/server.py` → `main`, at `store.heartbeat_file.unlink`); set page state through a running server instead (pilot-static-tooling test prune, 2026-11-23). An `aislop-ignore-next-line` inside a multi-line expression goes on the line directly above the line aislop reports, not above the statement (pilot-static-tooling Task 8, 2026-11-23). Run prettier on crank-pilot from `plugins/crank-pilot`: its `.prettierignore` is read only from the working directory, so `prettier --write` from the repo root reformats the vendored `page/vendor/*.min.js` (`prettier --check plugins/crank-pilot/page/vendor` from the root flags 2 files, from the plugin none; pilot-branch-review, 2026-11-23). A page-test fixture for a value the server computes, such as a kept version's `file`, uses a value the page could not derive and answers only that value, so a page that ignores the server's value fails (pilot-branch-review's review found five fixtures serving the path the page used to build itself, 2026-11-23). Other component directories shown above are supported by the plugin format when a plugin needs them.

`plugins/crank/skills/crank-health/scripts/health.py` is the scanner crank-health's steps run (the mechanical half of a health run is a script, not prose an agent follows, because an agent running the analyzers by hand spends most of its shell calls on shell quirks, hand-written output parsers and re-derived denominators, and no two runs write findings the same way). It inventories a repo, chooses each project's analyzers, runs them, and writes every finding in one schema; `healthlib/` holds one module per language reference (`jsts.py` beside `references/jsts.md`), plus `common.py`, `properties.py`, `inventory.py` and `grade.py` for their references and the shared `cli`, `runner`, `settle` and `report` modules. A quick-profile command, an ownership rule's implementation and a severity lookup live in that code only, and each reference says how to read the rows the code writes: stating a command in both places is how the earlier `detect.sh` drifted from the references until it was deleted. The skill prose addresses the script relative to the skill's own directory, never through `${CLAUDE_PLUGIN_ROOT}`. It needs Python 3.11 and the standard library alone. Test it with `python3 -m unittest discover -s plugins/crank/skills/crank-health/scripts/tests`, which the gate also runs. To check that a scanner change keeps its output, scan one fixed `git worktree add` checkout with the old and the new scanner and diff the run dirs: scanning `.` also diffs the edit's own dirty-path count and Python line count (health-deslop Task 2, 2026-11-10). A row's printed name is `Row.label` (tool plus subject), and every `--tool` filter matches it through `healthlib/cli.py` → `tool_named`, never `Row.tool` alone: tools.md showed `model check m/X.tla` while `rerun` and `verdict` matched only the bare tool (health-model-check review, 2026-11-29). `grades.md`'s basis lists four reasons and folds the rest into `… N more` (`healthlib/grade.py` → `_why_not`), so a reference never promises a row's text appears there (the same review found two references that did).

`tools/` holds standalone utilities that no marketplace catalog lists. `tools/claude-effort/claude_effort.py` is a standard-library curses TUI that edits the effort and auto-compact keys in your user settings. It also shows each model's effort precedence, the level a session or subagent on that model starts at, and the window at which that model's sessions compact. Run it from a project directory with `python3 tools/claude-effort/claude_effort.py`, and test it with `python3 -m unittest discover tools/claude-effort`.

> **Common mistake**: only `plugin.json` goes inside `.claude-plugin/` or `.codex-plugin/`. Skills, commands, agents, hooks, scripts, and other runtime files live at the **plugin root**.

> **`CLAUDE.md` is a symlink to `AGENTS.md`.** Edit `AGENTS.md` and stage that path: `git add CLAUDE.md` reports success and stages nothing, leaving the edit in the worktree.

---

## Authoring a new plugin

1. `mkdir -p plugins/<name>/.claude-plugin`
2. Write `plugins/<name>/.claude-plugin/plugin.json`:
   ```json
   {
     "name": "<name>",
     "description": "...",
     "version": "0.1.0",
     "author": { "name": "Chris" }
   }
   ```
3. Add components (`skills/`, `agents/`, `hooks/`, …) at the plugin root.
4. Register it in `.claude-plugin/marketplace.json` under `plugins[]`:
   ```json
   { "name": "<name>", "source": "./plugins/<name>", "description": "...", "version": "0.1.0", "category": "tools" }
   ```
5. If the plugin should work in Codex too, add `plugins/<name>/.codex-plugin/plugin.json`:
   ```json
   {
     "name": "<name>",
     "version": "0.1.0",
     "description": "...",
     "keywords": ["..."],
     "interface": { "displayName": "<Title Case>", "developerName": "Chris Liva" }
   }
   ```
6. Register cross-harness plugins in `.agents/plugins/marketplace.json`:
   ```json
   {
     "name": "<name>",
     "source": { "source": "local", "path": "./plugins/<name>" },
     "category": "tools",
     "policy": {
       "installation": "AVAILABLE",
       "authentication": "ON_INSTALL"
     }
   }
   ```
7. Test locally without reinstalling in Claude Code:
   ```bash
   claude --plugin-dir ./plugins/<name>
   ```
   Then `/reload-plugins` inside the session after edits.
8. Test Codex installation after Codex manifest or marketplace changes:
   ```bash
   codex plugin add <name>@liva-toolbench
   ```

---

## Cross-harness plugins (Claude Code + Codex)

Cross-harness plugins ship for **both** Claude Code and Codex — they carry a
`.codex-plugin/plugin.json` beside `.claude-plugin/plugin.json`, and both manifests
read the same `skills/` tree. Every current marketplace plugin except the three Claude-only plugins (`agent-effort`, `crank-pilot` and `living-la-liva-loca`)
is cross-harness, and *Repo layout* names each one.

**The Codex manifest** mirrors the Claude one for `name`, `version`, `description`,
and `keywords`, and adds an `interface` block for Codex display metadata:

```json
{
  "name": "<name>",
  "version": "<x.y.z>",
  "description": "...",
  "keywords": ["..."],
  "interface": {
    "displayName": "<Title Case>",
    "developerName": "Chris Liva"
  }
}
```

`crank-lite` uses a richer Codex `interface` with `shortDescription`,
`longDescription`, `category`, `capabilities`, and `defaultPrompt`; follow that shape
when the plugin needs a better Codex marketplace presentation.

**Two things make a plugin installable under Codex, not one** — a valid
`.codex-plugin/plugin.json` is necessary but not sufficient:

1. The per-plugin `.codex-plugin/plugin.json` above.
2. An entry in the repo's **Codex marketplace index**, `.agents/plugins/marketplace.json`
   — the local-marketplace catalog Codex reads (`codex plugin marketplace list` shows it
   rooted at the repo). A plugin absent from it can't be installed even with a perfect
   `.codex-plugin/plugin.json`: `codex plugin add <name>@liva-toolbench` fails with
   *"not found in marketplace."* Add a `local` source entry beside the others:

   ```json
   {
     "name": "<name>",
     "source": { "source": "local", "path": "./plugins/<name>" },
     "category": "tools",
     "policy": {
       "installation": "AVAILABLE",
       "authentication": "ON_INSTALL"
     }
   }
   ```

   Then `codex plugin add <name>@liva-toolbench` to install (re-run after a version bump
   to refresh the snapshot). This index is **separate from** Claude's
   `.claude-plugin/marketplace.json` and must be kept in sync by hand — it's easy to ship
   a `.codex-plugin/` manifest and forget to register the plugin here.

**Cross-harness skills keep shared instructions but use per-harness metadata.**
Keep the Claude Code fields a skill needs in `SKILL.md`; Codex tolerating an unknown
frontmatter key does not make that key a Codex control. Put Codex-specific UI and
invocation metadata in the skill-local `skills/<skill-name>/agents/openai.yaml` —
not the plugin root's `agents/` directory:

```yaml
interface:
  display_name: "My Skill"
  short_description: "A 25-64 character UI description"
  default_prompt: "Use $my-skill to ..."

policy:
  allow_implicit_invocation: false
```

Quote string values. `default_prompt` must mention the skill as `$<skill-name>`
(including the plugin namespace when installed from a plugin). Codex defaults
`allow_implicit_invocation` to `true`; set it to `false` whenever the shared
`SKILL.md` has Claude Code's `disable-model-invocation: true`. One field does not
configure the other harness.

**In a cross-harness plugin, skill/agent bodies must not depend on Claude-only
preprocessing** — none of it runs under Codex:

- `${CLAUDE_PLUGIN_ROOT}`, `${CLAUDE_SKILL_DIR}`, and every other `${CLAUDE_*}` substitution
- `@file` includes
- `` !`cmd` `` / ` ```! ` bang shell execution
- `$ARGUMENTS`, `$0`, `$1`, and named argument substitution

**Skill prose must be harness-agnostic, not just preprocessing-free.** Describe
subagent work at the capability level ("dispatch a standard-tier subagent to …"),
never with Claude-specific tool or agent-type names, and never by referencing this
repo's internal agent definitions (`crank-*` agents). Per-harness specifics — the
standard/heavy subagent model tiers and effort mappings for Claude Code, Codex, and
Cursor — live in one small XML block per skill, not scattered through the body.

**A skill runs alone.** Each crank skill is used on projects that run no other crank
skill, so a step that reads another skill's artifact, such as a plan under `.crank/`,
is conditional on the project having one. Name the sources a step may consult and
leave the search to the agent; write a procedure only when a transcript shows the
agent failing without one.

**Sharing a reference file between two skills:** keep the **canonical** file in one
skill's directory and commit a **real copy** into every other skill that needs it,
each `SKILL.md` referencing its own copy with a relative link — `[FILE.md](FILE.md)`.
**Never symlink** (the Codex plugin installer drops symlinks
when it snapshots a plugin, so symlinked reference files silently vanish from Codex
installs — real copies are the only shape that survives every harness). Don't add a
`_shared/` dir reached by an absolute or `${CLAUDE_PLUGIN_ROOT}` path either. Example:
the canonical `SUBAGENT-TIERS.md` and `VOCABULARY.md` live in
`plugins/crank/skills/crank-review/`, and the canonical `READBACK.md`, `PILOT.md`,
`STAGES.md`, `DOMAIN-DOCS.md` and `ARTIFACT-HOME.md` in
`plugins/crank-lite/skills/crank-lite/`; the other skills carry identical copies.
The gate's `CANONICAL` map is the list.

Copies are synced by hand, like version strings: edit the canonical file, re-copy it
over the others, and run the repo's gate before committing (see *The repo's gate*
below). The gate holds a copy to the canonical byte for byte, and fails just as
loudly when a skill links a reference whose copy is gone.

The adversarial-review briefs (`crank-lite`'s spec and plan phases, `crank-review`, `crank-deslop`, `crank-refine`, `lite-execute`) paraphrase `VOCABULARY.md`'s terms per phase (over a spec, a plan, a diff, a scope of standing code); they are not copies of one rubric. When editing a brief, align its meaning with the definition in `VOCABULARY.md`, not its wording, and don't flatten a per-phase qualifier into a generic copy. The class search and the security list are the exception: each code review brief points at their one definition in `VOCABULARY.md`'s `Code language` section instead of restating them.

---

## The repo's gate

`python3 scripts/check-reviewer-briefs.py` is the repo's only gate command. Run it
after editing any skill, brief, or reference file, and before every commit; it
prints one line per failed check and exits non-zero when any fails.

It holds every adversarial-reviewer and review-merge dispatch site to the rules
their prose carries — each sends its whole lookup frontier as one batch, names what it reads,
(for a site listed in `APPLY_LITERALS`) lands findings through one
uniqueness-asserting edit script, and carries the flag phrases its own `FLAG_LITERALS`
entry names — and holds every site to prose free of cost justification and of the
Claude-only preprocessing listed under *Cross-harness plugins*. Beyond the sites, it
presence-checks the literals an orchestrator skill's own prose promises, and the class
search and security list that `VOCABULARY.md`'s `Code language` section holds for every
review brief — the `PRESENCE_LITERALS` map — with no vocabulary or preprocessing rule applied. It also
replaces the hand-run `diff -q` loop over the reference copies: for every reference a
skill's own markdown links, the copy must exist and match its canonical. It resolves
every prose pointer to a section (`FILE.md → Heading`, the `` `Heading` `` section of
`FILE.md`, `FILE.md`'s Heading section) against the headings of the file beside the
pointer, so renaming or splitting a heading fails the gate instead of stranding the
pointers that name it. It compiles `crank-wizard`'s Go template (`go vet`,
then `go build` natively and with `GOOS=windows`), so a template edit that breaks
either shipped OS fails the gate on this darwin machine instead of on a teammate's.
It runs the tests of `crank-health`'s scanner, which need no network and no
analyzer on PATH. It runs the tests of `crank-pilot`, which start loopback servers on
OS-assigned ports and need no network. Both suites run through one `check_unittests(failures, <dir>)`; a new suite adds a call to it, never a copy of it. It also runs the page tests of `crank-pilot` on Node against jsdom, and fails with `run pnpm install --frozen-lockfile first` when jsdom is not installed (docs/adr/0006-page-tests-run-on-node-and-jsdom.md). It then runs crank-pilot's pinned tools through one `check_tool(failures, label, argv, cwd, env, focus)`, called from `check_pilot_tools`; a new tool adds an entry to that list, never a copy of the runner. A tool that exits non-zero fails with a `FAIL crank-pilot <label>:` line carrying the last six lines of its output (aislop's carries each `[ERROR]` line and its location instead, since its output ends in a repair-plan footer), and a missing binary fails with its name. The Python tools run from `plugins/crank-pilot` out of its `.venv/bin/`: `ruff check`, `ruff format --check`, `pyright`, `vulture` and `complexipy --failed`. The JS tools run out of the root `node_modules/.bin/`: `oxlint --deny-warnings`, `prettier --check .` (from the plugin, so its `.prettierignore` is read), `tsc --noEmit`, `knip`, `fallow health`, `fallow dead-code` and `aislop scan`. Two lock checks, `pnpm install --frozen-lockfile --offline --lockfile-only` and `uv lock --check --offline`, fail a dependency edited without its lock and leave `node_modules/` and `.venv/` alone. The Python tools need `.venv/bin/ruff`, not just `.venv/`, because a failed `uv sync` leaves an empty `.venv/`. When `node_modules/.bin/oxlint` is missing the JS checks fail once with `FAIL crank-pilot JS tools: run pnpm install --frozen-lockfile first`, and when `plugins/crank-pilot/.venv/bin/ruff` is missing the Python checks fail once with `FAIL crank-pilot Python tools: run uv sync --locked in plugins/crank-pilot first`. Pyright needs `node` on PATH, and then runs offline. Finally it runs `claude plugin validate plugins/agent-effort --strict`
and `claude plugin test plugins/agent-effort` on the installed Claude Code (the gate
depends on the `claude` CLI, because the mod's API changes between releases, and the mod's
tests can keep passing while validate reports type errors nothing ran). A
failure there after a Claude Code update means the engine moved, not the commit under test.

A pinned literal records what the prose promised when it was pinned; it does not
freeze the wording (a gate literal must not block a better
wording). When a rewrite carries the same behavior in new words, change the literal
in `FLAG_LITERALS`, `PRESENCE_LITERALS`, or `BATCH_LITERALS` in the same commit. The
strings running code parses are a different kind of contract and change only with
that code: the Pre-flight and Progress lines `scripts/smoke/lite-execute/score.py`
scores.

`python3 scripts/measure-review-cost.py <transcript.jsonl | directory>` is the
companion measurement, not a gate. It reports how a review thread spent its turns —
requests, billed input, the apply/probe/report/other split, and the
tool-calls-per-request histogram — so a reviewer that looks things up one at a time
is visible in a number. Handed a directory it recurses, which reaches
`<session>/subagents/**/*.jsonl`, where a subagent's own turns live.
`scripts/fixtures/` is its oracle: `review-thread.jsonl` pins the counting rules and
`apply-shapes.jsonl` pins every apply tool, every shell-write form, and the
non-lookup bucket.

`scripts/smoke/lite-execute/` measures a lite-execute prose change on the models that
execute it. Read its README before a run, because it lists the scenarios and their
fixtures' traps, the `batch.sh` and `score.py` commands, the run budget, and how to read
a score. `python3 -m unittest discover -s scripts/smoke/lite-execute` tests how its scorer reads a review return.

`scripts/smoke/crank-lite/` does the same for crank-lite's brainstorm, spec, and plan
phases, driving each interview with a scripted user that agrees with every round. Its
README lists the scenarios and which behaviors its `score.py` counts and which need
a blind transcript read.

`scripts/skill-eval.sh [skill-name ...]` runs NVIDIA SkillEvaluator over the skills and
writes its reports to `reports/skill-eval/`. It is a second opinion, not a gate. It runs
Tier 1 (schema, security, PII, quality and harness checks, no model) on each named skill,
or on every skill, and Tier 2 similarity of every skill's name and description, using
Ollama's `nomic-embed-text` embeddings on this machine. It scans a copy of the tracked
and unignored files (a scan of the worktree counts the gate's
ignored `__pycache__` and `.complexipy_cache` dirs as shipped bytecode and fails
crank-health on bytecode findings no install carries). Some findings are known false
positives, so leave the code alone: crank-health's Bandit B610 (a method named
`.extra()`, not Django's) and B314 (cppcheck XML the scanner wrote itself) and its
`dict(os.environ)` "harvesting"; crank-wizard's `.env` "credential access", which is
the wizard's job. SkillSpector reports crank-health incomplete, because it
does not resolve some linked references and skips executable files, and an incomplete
scan fails Tier 1. In Tier 2, a rising similarity score means two descriptions compete
for selection.

`scripts/skill-eval-tier3.sh <skill-name> [cases]` runs SkillEvaluator's Tier 3 on one
skill: Claude Code (Sonnet unless `SKILL_EVAL_AGENT_MODEL` names another model) does each
case with and without the skill, and Opus (`SKILL_EVAL_LLM_MODEL` overrides it) writes the
cases and grades the attempts. Every session signs in with a `claude setup-token` token that
the script reads from the `skill-eval-claude-oauth` Keychain item (Tier 3 bills the Claude subscription, not API credits, and Opus, not a local model, writes
and grades the cases). SkillEvaluator calls its case writer and judge through an
OpenAI chat API, so `scripts/claude_chat_shim.py` serves one on 127.0.0.1 and answers each
request with a `claude -p` session that has no tools and an empty `CLAUDE_CONFIG_DIR`, so
none of the user's CLAUDE.md, plugins or hooks shape a grade. SkillEvaluator
1.0.1 accepts only an API key for Claude Code, so the script builds a venv under
`~/.local/share/liva-toolbench/` and applies `scripts/skillevaluator-oauth.patch`, which
forwards `CLAUDE_CODE_OAUTH_TOKEN` and `CLAUDE_FORCE_OAUTH` and skips the API-catalog probe
a subscription token cannot pass. A version bump of SkillEvaluator needs the patch redone.
Each case is two headless sessions, which count against a skill change's three-run budget
(see *Iteration loop*), and `cases` defaults to 1. The sessions run under SkillEvaluator's
local mode, its own Seatbelt sandbox with an isolated `HOME` and open network egress, not
`scripts/smoke/sandboxed_claude.py`. The staged copy drops `disable-model-invocation`,
because SkillEvaluator ignores it and Claude Code honors it, and with it the with-skill arm
could never load 13 of the 14 skills. A first run writes starter cases to the report
directory; review them and copy them to `scripts/skill-eval-cases/<skill>.json`, which
later runs reuse.

---

## Deprecated skills

`deprecated/skills/` holds skills the marketplace no longer offers (`crank`,
`crank-execute`, `crank-deepen`, `lite-deepen`, `effective-html`), kept so a user can
read one or copy it into a skills directory by hand (`deprecated/README.md`). They are
frozen: no catalog lists them, the gate scans only `plugins/`, and their reference
copies no longer track the canonicals. Don't edit them, and don't point a live skill at
one; a fix belongs in the live skill that replaced it.

---

## Bumping a plugin version

A plugin's version is **duplicated across several files that must be kept in sync by hand** — bump them together in one commit, or installers read a stale version. For a plugin named `<name>`:

| File | What to change | Applies to |
| ---- | -------------- | ---------- |
| `plugins/<name>/.claude-plugin/plugin.json` | top-level `"version"` | every plugin |
| `.claude-plugin/marketplace.json` → the plugin's entry in `plugins[]` | that entry's `"version"` | every plugin |
| `plugins/<name>/.codex-plugin/plugin.json` | top-level `"version"` | **cross-harness plugins only** |

So a **Claude-only** plugin has **two** version strings to bump, and a **cross-harness**
plugin has **three**. Forgetting the
marketplace-catalog copy is the easy miss — the per-plugin manifest and the catalog entry
are separate files.

`.agents/plugins/marketplace.json` (the Codex marketplace index) carries **no** `version` field, so there is nothing to bump there; its `source`, `category`, and `policy` metadata are unversioned. After a cross-harness bump, re-run `codex plugin add <name>@liva-toolbench` to refresh its snapshot instead.

Verify every copy agrees before committing — all should show the **same new** version with no straggler on the old number:

```bash
grep -rn --include='*.json' '"version"' plugins/<name> .claude-plugin/marketplace.json
```

(The `marketplace.json` grep also lists sibling plugins; read the line for `<name>`.)

---

## Magic syntax cheat sheet

> **Claude-only.** Everything in this section is Claude Code preprocessing — it does
> **not** run under Codex. In a cross-harness plugin (see *Cross-harness plugins*),
> avoid all of it; use plain prose + relative file links instead.

These work inside skill `SKILL.md` and command `.md` bodies. They are **preprocessing** — they expand before Claude sees the content.

### Bang prefix `` !`<command>` `` — inline shell

Runs a shell command and replaces the marker with the command's stdout before the prompt is sent to Claude. Use this to inject live state (git diff, file listing, env versions).

```markdown
## Current changes
!`git diff HEAD`

## Recent files
!`ls -lt | head -5`
```

For multi-line commands, open a fenced block with ` ```! `:

````markdown
```!
node --version
npm --version
git status --short
```
````

Bang execution can be globally disabled via `"disableSkillShellExecution": true` in settings.

### `@` file references

Inside skill or command bodies, `@path/to/file.md` inlines the file's contents at preprocess time. Useful for sharing reference material between skills without duplicating it.

### Argument substitution

| Marker          | Expands to                                                                |
| --------------- | ------------------------------------------------------------------------- |
| `$ARGUMENTS`    | Full argument string passed after the slash command                       |
| `$0`, `$1`, …   | Shorthand for `$ARGUMENTS[0]`, `$ARGUMENTS[1]`, … (shell-style quoting)   |
| `$<name>`       | Named argument declared in `arguments:` frontmatter                       |

Multi-word arguments need quotes: `/my-skill "hello world" second` → `$0` = `hello world`, `$1` = `second`.

### Environment variables (string substitution)

| Variable                   | Meaning                                                                              |
| -------------------------- | ------------------------------------------------------------------------------------ |
| `${CLAUDE_PLUGIN_ROOT}`    | Plugin install dir. Use in **hook commands** to reference bundled scripts.            |
| `${CLAUDE_PLUGIN_DATA}`    | Plugin's persistent data dir (survives plugin updates).                              |
| `${CLAUDE_SKILL_DIR}`      | Directory containing the current `SKILL.md`. Use in `` !`...` `` to call bundled scripts. |
| `${CLAUDE_SESSION_ID}`     | Current session id — handy for per-session log filenames.                            |
| `${CLAUDE_EFFORT}`         | Active effort level (`low`/`medium`/`high`/`xhigh`/`max`).                           |

### Tool calls Claude can make from inside a skill/agent body

When you write skill or agent prose, you can instruct Claude to use specific tools. The names that matter:

- **`Skill`** — invokes another skill by name. `Skill(name="...", args="...")`. Use for composition.
- **`AskUserQuestion`** — pops a structured question UI to the user. Prefer over plain prose questions when you need a discrete answer.
- **`Agent`** — spawns a subagent by `subagent_type`. Use to delegate research/work into its own context window.
- **`@<agent-type>`** in user prose (and inside skills) is the shorthand a user types to mention an agent (e.g. `@example-reviewer can you check this?`). It maps to the `Agent` tool with that subagent type.
- **`TaskCreate` / `TaskUpdate`** — for multi-step work, track progress so the user can see it.
- **`Bash`, `Read`, `Edit`, `Write`, `Grep`, `Glob`** — the standard file/shell tools, gated by `allowed-tools`.

Inside a skill, listing a tool in `allowed-tools` pre-approves it (no permission prompt) while the skill is active. Examples:

```yaml
allowed-tools: Read Grep Glob              # allowlist some safe tools
allowed-tools: Bash(git add *) Bash(git status *)   # narrow Bash matchers
```

---

## Skill frontmatter (portable fields + Claude Code extensions)

`name` and `description` are required portable Agent Skills fields;
`allowed-tools` is portable but experimental. The remaining fields shown below
are Claude Code extensions. Cross-harness skills may retain them for Claude Code,
but must use `agents/openai.yaml` for Codex-specific UI and invocation policy.

```yaml
---
name: my-skill                       # portable; must match the directory name
description: When to use this skill  # portable and required; drives matching
when_to_use: Extra trigger phrases   # Claude Code
argument-hint: "[name] [format]"     # Claude Code autocomplete hint
arguments: name format               # Claude Code positional arguments
disable-model-invocation: true       # Claude Code explicit-only; mirror in openai.yaml
user-invocable: false                # Claude Code model-only invocation
allowed-tools: Read Grep             # portable but experimental
model: sonnet                        # Claude Code model override
effort: high                         # Claude Code effort override
context: fork                        # Claude Code forked context
agent: Explore                       # Claude Code subagent type
paths: "src/**/*.ts"                 # Claude Code path-scoped loading
hooks: { PreToolUse: [...] }         # Claude Code skill-scoped hooks
---
```

**Rule of thumb for descriptions**: lead with the use case, include trigger phrases the user is likely to say, keep combined `description` + `when_to_use` under ~1,500 chars (it gets truncated).

For cross-harness skills, keep `description` itself within the portable Agent
Skills limit of 1,024 characters and put the Codex trigger conditions directly
in it; Codex does not use Claude Code's `when_to_use` extension.

---

## Agent frontmatter (most-used fields)

```yaml
---
name: example-reviewer               # required
description: When Claude should delegate to me. Mention "use proactively" if appropriate.
tools: Read, Grep, Glob, Bash        # allowlist; omit to inherit all tools
disallowedTools: Write, Edit         # denylist (applied first)
model: sonnet                        # sonnet | opus | haiku | inherit | full id
permissionMode: default              # acceptEdits | auto | dontAsk | bypassPermissions | plan
maxTurns: 20
skills: [code-review-style]          # preload skill bodies into the agent's context
mcpServers: [github, { playwright: { type: stdio, command: npx, args: [...] } }]
memory: project                      # user | project | local — enables cross-session memory
background: false
isolation: worktree                  # run in a temp git worktree
color: blue                          # red | blue | green | yellow | purple | orange | pink | cyan
---

You are <role>. When invoked: ...
```

> **Plugin-agent restriction**: `hooks`, `mcpServers`, and `permissionMode` are **ignored** when an agent is loaded from a plugin. Move the agent into `~/.claude/agents/` or `.claude/agents/` if you need them.

---

## Hooks (`hooks/hooks.json`)

```json
{
  "description": "What this set of hooks does",
  "hooks": {
    "PostToolUse": [
      {
        "matcher": "Write|Edit",
        "hooks": [
          {
            "type": "command",
            "command": "${CLAUDE_PLUGIN_ROOT}/scripts/format.sh",
            "timeout": 30
          }
        ]
      }
    ]
  }
}
```

Common events: `SessionStart`, `SessionEnd`, `UserPromptSubmit`, `PreToolUse`, `PostToolUse`, `Stop`, `SubagentStop`, `PreCompact`, `Notification`, `PermissionRequest`. Hook scripts get the tool input as JSON on stdin (use `jq`) and can emit a permission decision on stdout.

---

## Marketplace manifest (`.claude-plugin/marketplace.json`)

Required: `name`, `owner.name`, `plugins[]`. Each plugin entry needs `name` + `source`. The current catalog uses local relative paths, but source can be:

| Source kind   | Shape                                                          |
| ------------- | -------------------------------------------------------------- |
| Relative path | `"./plugins/foo"` (relative string sources must start with `./`) |
| GitHub        | `{ "source": "github", "repo": "owner/repo", "ref": "v1" }`    |
| Git URL       | `{ "source": "url", "url": "https://...", "sha": "..." }`      |
| Git subdir    | `{ "source": "git-subdir", "url": "...", "path": "tools/..." }` |
| npm           | `{ "source": "npm", "package": "@scope/pkg", "version": "1" }` |

For relative string sources, keep the `./` prefix — write `"source": "./plugins/foo"`,
not `"source": "plugins/foo"`. Object sources use the shapes above instead of a
relative string.

---

## Iteration loop

```bash
# fast feedback while developing one plugin
claude --plugin-dir ./plugins/<name>
```

Headless runs (`claude -p …`) bill against the Claude subscription and count toward
the account's usage limit: on 2026-10-05, after about 65 Sonnet smoke sessions in one
afternoon, 14 sessions in a five-minute window returned the account's spend-limit
message instead of running. A change to a skill gets at most three smoke or eval runs
in all, counting every rep and base arm: one Sonnet run per scenario the change touches, compared against earlier
runs of the base, with a moved check settled by reading transcripts rather than by
another rep. Both `batch.sh` scripts hold this budget: they require `SMOKE_SCENARIOS`,
run Sonnet unless `SMOKE_MODELS` names other models, and exit before starting more than
`SMOKE_MAX_RUNS` sessions (default 3). The harnesses drive Claude Code; the skills they
measure stay harness-agnostic (see *Cross-harness plugins*). Check a batch's streams for
the limit message before scoring it, since a limited run scores as a behavior failure.

A headless session skips permission prompts on your machine, so every harness starts it
through `scripts/smoke/sandboxed_claude.py` or its `settings()` and `session_env()`: on
2026-10-31 an eval session authenticated to a real Gitea server with the user's SSH key
and pulled later commits into its workspace. The file holds the OS sandbox settings, the
environment allowlist, and the tool allowlist (shell commands reach
only package registries, and a session gets only the tools the skills use). The sandbox
covers shell commands only, so `Read`, `Edit`, `Write`, and `WebFetch` stay outside it;
a harness that needs those bounded adds a `PreToolUse` hook, as `crank-lite-slim` does.
The `spec-backend-pilot` scenario alone runs with `allowLocalBinding` on and the `crank-pilot` directory readable, through the wrapper's `SMOKE_PILOT_DIR`.

Inside the session:
- `/reload-plugins` — picks up edits to plugin files
- `/agents` — inspect/edit subagents
- `/plugin` — manage installed plugins
- `What skills are available?` — confirm yours appears

A headless smoke run that counts a keyword (`grep -ci prototype`) catches the phase
narrating a rule it evaluated, not only the behavior: a trigger placed in a phase's
"before the first question" preamble made 4 of 4 crank-lite backend runs print "no
prototype offer applies", while the same rule hung off the question it gates printed
0 on 4 of 4 (prototype-offer smoke, 2026-09-21). Word a conditional rule as the
action it gates, and read the transcript line behind any non-zero count.

---

## State a rule's reason beside the rule

A rule in a skill carries its reason in plain prose, in the same sentence or the
next: what the rule prevents, or why the option it rules out loses. Where a future
review could plausibly reverse a choice (offline vs CDN, port vs direct call, which
library), name the option ruled out, so a coding agent does not suggest it again.

The reason is general and undated. It carries no date, run count, cost figure,
session, or effort name, and no label such as "per project decision": an incident
goes stale while the rule it prompted still stands, and the agent running the skill
reads every line on every run. The run that showed a rule was needed goes in the
commit body. A sentence that only restates its rule is cut.

`crank-micro` is the exception: its skill files carry no rationale, and each settled
choice is an ADR under `docs/adr/`, because the agent running a skill reads every
inline note on every run, and the note is written for whoever edits the skill.

---

## Official documentation

- OpenAI plugins: <https://developers.openai.com/plugins>
- OpenAI plugin packaging and marketplace metadata: <https://developers.openai.com/plugins/build/plugins>
- OpenAI skill authoring and metadata: <https://learn.chatgpt.com/docs/build-skills>
- Portable Agent Skills specification: <https://agentskills.io/specification>
- Plugins: <https://code.claude.com/docs/en/plugins>
- Plugins reference (full schema): <https://code.claude.com/docs/en/plugins-reference>
- Plugin marketplaces: <https://code.claude.com/docs/en/plugin-marketplaces>
- Discover and install plugins: <https://code.claude.com/docs/en/discover-plugins>
- Skills: <https://code.claude.com/docs/en/skills>
- Subagents: <https://code.claude.com/docs/en/sub-agents>
- Slash commands (legacy — merged into skills): <https://code.claude.com/docs/en/slash-commands>
- Commands reference (built-ins + bundled skills): <https://code.claude.com/docs/en/commands>
- Hooks: <https://code.claude.com/docs/en/hooks>
- MCP servers: <https://code.claude.com/docs/en/mcp>
- Permissions: <https://code.claude.com/docs/en/permissions>
- Settings: <https://code.claude.com/docs/en/settings>
- Memory / CLAUDE.md: <https://code.claude.com/docs/en/memory>
- Doc index for further discovery: <https://code.claude.com/docs/llms.txt>
