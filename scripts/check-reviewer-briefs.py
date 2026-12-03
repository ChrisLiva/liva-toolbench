#!/usr/bin/env python3
"""Gate the adversarial-review sites, the orchestrator skills' promised
literals, the hand-synced reference copies, the prose pointers to sections,
the wizard template, crank-health's scanner, crank-pilot's tests and page
tests, and the agent-effort mod.

Prints one line per failed check and exits 1 when any fails, 0 when all pass.
Run from the repository root: python3 scripts/check-reviewer-briefs.py
"""

import json
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# The adversarial-reviewer and review-merge dispatch sites: brief files, plus the
# crank-lite review skill that carries its reviewer instruction as dispatch prose,
# and crank-execute's plan walk, a lookup-heavy dispatch held to the same batch rule.
SITES = [
    "plugins/crank/skills/crank/PLAN-REVIEW-BRIEF.md",
    "plugins/crank/skills/crank/SPEC-REVIEW-BRIEF.md",
    "plugins/crank/skills/crank/MERGE-BRIEF.md",
    "plugins/crank/skills/crank-execute/PLAN-WALK-BRIEF.md",
    "plugins/crank/skills/crank-execute/PER-TASK-REVIEW-BRIEF.md",
    "plugins/crank/skills/crank-execute/FINAL-REVIEW-BRIEF.md",
    "plugins/crank/skills/crank-execute/FINAL-MERGE-BRIEF.md",
    "plugins/crank/skills/crank-execute/RE-REVIEW-BRIEF.md",
    "plugins/crank/skills/crank-review/REVIEW-BRIEF.md",
    "plugins/crank/skills/crank-deslop/SLOP-BRIEF.md",
    "plugins/crank/skills/crank-deslop/STRUCTURE-BRIEF.md",
    "plugins/crank/skills/crank-deslop/PROSE-BRIEF.md",
    "plugins/crank/skills/crank-refine/STRUCTURE-BRIEF.md",
    "plugins/crank/skills/crank-refine/REUSE-BRIEF.md",
    "plugins/crank/skills/crank-refine/SCOPE-BRIEF.md",
    "plugins/crank-lite/skills/lite-execute/REVIEW-BRIEF.md",
    "plugins/crank-lite/skills/lite-review/SKILL.md",
    "plugins/crank-lite/skills/crank-lite/PLAN-REVIEW-BRIEF.md",
    "plugins/crank-lite/skills/crank-lite/SPEC-REVIEW-BRIEF.md",
]

# Every site sends its whole frontier as one batch per turn.
BATCH_LITERALS = ["as one batch", "frontier"]

# Each site that names what it reads names it in its own words.
READ_LITERALS = {
    "plugins/crank/skills/crank/PLAN-REVIEW-BRIEF.md": ["the plan's frame"],
    "plugins/crank/skills/crank/SPEC-REVIEW-BRIEF.md": ["Read the spec at"],
    "plugins/crank/skills/crank-execute/FINAL-REVIEW-BRIEF.md": ["read the spec in full"],
    "plugins/crank-lite/skills/crank-lite/PLAN-REVIEW-BRIEF.md": ["Read the plan in full"],
    "plugins/crank-lite/skills/crank-lite/SPEC-REVIEW-BRIEF.md": ["Read the spec in full"],
}

# The sites whose agent edits the artifact under review land its findings through one uniqueness-asserting edit script.
APPLY_LITERALS = {
    "plugins/crank/skills/crank/PLAN-REVIEW-BRIEF.md": ["plan-review-edits.py", "MISS", "refuted"],
    "plugins/crank/skills/crank/MERGE-BRIEF.md": ["spec-review-edits.py", "MISS", "refuted"],
}

# Flags a site's reviewer must carry, each named in that site's own words.
FLAG_LITERALS = {
    "plugins/crank/skills/crank/PLAN-REVIEW-BRIEF.md": [
        "unprobed oracle",
        "self-invalidating citation",
        "unclaimed file",
        "hollow stage gate",
        "unpinned requirement",
        "unreferenced prototype",
    ],
    "plugins/crank/skills/crank/SPEC-REVIEW-BRIEF.md": ["internal contradiction"],
    "plugins/crank/skills/crank/MERGE-BRIEF.md": ["style preference", "decision:"],
    "plugins/crank/skills/crank-execute/PER-TASK-REVIEW-BRIEF.md": ["unpinned", "repeatable mistake", "`## Code language`", "begins `pre-existing:`", "git show <BASE>:<path>"],
    "plugins/crank/skills/crank-execute/FINAL-REVIEW-BRIEF.md": ["prose the diff falsified", "repeatable mistake", "`## Code language`", "begins `pre-existing:`", "as an attacker would", "git show <BASE>:<path>"],
    "plugins/crank/skills/crank-execute/FINAL-MERGE-BRIEF.md": ["Plan decision:", "style preference", "one class search finds both", "`pre-existing:` Note"],
    "plugins/crank/skills/crank-execute/RE-REVIEW-BRIEF.md": ["shows no instance left", "Read none of the repo's rule files"],
    "plugins/crank/skills/crank-review/REVIEW-BRIEF.md": ["made untrue", "repeatable mistake", "`## Code language`", "guards the symptom", "the word `pre-existing`", "What can an attacker make it do?", "as an attacker would", "git show <BASE>:<path>"],
    "plugins/crank/skills/crank-deslop/SLOP-BRIEF.md": ["reflexive guard", "type-silencing cast"],
    "plugins/crank/skills/crank-deslop/STRUCTURE-BRIEF.md": ["code-judo", "spaghetti growth", "deletion test"],
    "plugins/crank/skills/crank-deslop/PROSE-BRIEF.md": ["made untrue", "fragile"],
    "plugins/crank/skills/crank-refine/STRUCTURE-BRIEF.md": ["design-judo", "spaghetti growth", "deletion test"],
    "plugins/crank/skills/crank-refine/REUSE-BRIEF.md": ["already-installed dependency", "needless dependency"],
    "plugins/crank/skills/crank-refine/SCOPE-BRIEF.md": ["unasked requirement", "speculative generality"],
    "plugins/crank-lite/skills/lite-execute/REVIEW-BRIEF.md": [
        "dead seam",
        "implementation-detail test",
        "redundant test",
        "repeatable mistake",
        "`## Code language`",
        "**Deletion**",
        "**speculative generality**",
        "**plan residue**",
        "**silenced check**",
        "**Falsified prose**",
        "git merge-base <default branch> HEAD",
        "Return it as `PRE-EXISTING`",
        "as an attacker would",
        "git show <Base>:<path>",
    ],
    "plugins/crank-lite/skills/lite-review/SKILL.md": ["repeatable mistake", "→ Code language", "guards the symptom", "\nPre-existing: `<file:line>`", "What can an attacker make it do?", "as an attacker would", "git show <BASE>:<path>"],
    "plugins/crank-lite/skills/crank-lite/PLAN-REVIEW-BRIEF.md": [
        "unverifiable check",
        "unretired risk",
        "uncited claim",
        "interface drift",
        "hollow stage gate",
        "dead seam",
        "unreferenced prototype",
    ],
    "plugins/crank-lite/skills/crank-lite/SPEC-REVIEW-BRIEF.md": ["ambiguity", "inaccuracy", "contradiction", "criteria gap", "open decision"],
}

# Files outside SITES that must carry a literal their own prose promises.
# Presence only: these are orchestrator skills, not reviewer dispatch sites, so
# the site vocabulary and preprocessing rules below do not reach them.
# A leading newline pins a literal to column zero.
PRESENCE_LITERALS = {
    "plugins/crank/skills/crank-execute/SKILL.md": [
        "**Promote it.**",
        "- **Promoted** —",
        "Standing defect rules",
        "**Stage gate.**",
        "plan-walk-<stage>.md",
        "](PLAN-WALK-BRIEF.md)",
        "\nBound: <Task <N>, the plan's last",
        "final-merge-rubric.md",
        "two or more stages",
        "a Note that begins `pre-existing:`",
        "The third round of surviving findings ends the task's loop",
        "a rule file's path or text",
        "the rule that prevents it",
    ],
    "plugins/crank/skills/crank-execute/IMPLEMENTER-BRIEF.md": ["## Standing defect rules", "reported under Observations as `pinned:"],
    "plugins/crank-lite/skills/lite-execute/SKILL.md": ["outlives the effort", "\nBound: <Task <N>, the plan's last", "`Prototype:` slot", "whatever the plan's stage count", "Record each `PRE-EXISTING` finding", "a rule file's path or text", "the rule that prevents it"],
    "plugins/crank-lite/skills/lite-execute/DISPATCH.md": ["\nPrototype: <"],
    # the class search and the security list have one home, which every review brief cites
    "plugins/crank/skills/crank/VOCABULARY.md": [
        "## Code language",
        "repeatable mistake",
        "every writer to that destination",
        "its twin path",
        "work superlinear in the size of outside input",
        "No security finding:",
    ],
    "plugins/crank/skills/crank/PLAN.md": ["long plan", "A requirement is a Behavior line", "](PROTOTYPE.md)", "whatever the plan's stage count", "](PILOT.md)"],
    "plugins/crank/skills/crank/SKILL.md": ["](MERGE-BRIEF.md)", "whatever the plan's stage count", "](PILOT.md)"],
    "plugins/crank/skills/crank/PLAN-TEMPLATE.md": ["\nPrototype: <"],
    "plugins/crank/skills/crank/SPEC.md": ["Cite what you assert", "](PROTOTYPE.md)", "](PILOT.md)"],
    "plugins/crank-lite/skills/crank-lite/PLAN.md": ["long plan", "](PROTOTYPE.md)", "](PLAN-REVIEW-BRIEF.md)", "one heavy-tier reviewer", "](PILOT.md)"],
    "plugins/crank-lite/skills/crank-lite/SKILL.md": ["](PILOT.md)", "Land each finding the reviewer returns"],
    "plugins/crank/skills/crank/BRAINSTORM.md": ["](PROTOTYPE.md)", "](PILOT.md)"],
    # each plugin's interview protocol is the one hook that makes a phase keep the glossary and ADRs
    "plugins/crank/skills/crank/GRILLING.md": ["](DOMAIN-DOCS.md)"],
    "plugins/crank-lite/skills/crank-lite/INTERVIEW.md": ["](DOMAIN-DOCS.md)"],
    "plugins/crank-lite/skills/crank-lite/SPEC.md": [
        "](PROTOTYPE.md)",
        "](SPEC-REVIEW-BRIEF.md)",
        "one heavy-tier reviewer",
        "](PILOT.md)",
        # per project decision: crank-lite-slim's eval would pass this step's removal, so the gate holds it byte for byte
        "4. **Before closing the interview, walk the failure catalogue**, settling each item by a fact lookup, a policy question, or an acceptance criterion:\n"
        "   - absence;\n"
        "   - permission family (which sibling failures get the same treatment — EPERM beside EACCES);\n"
        "   - staleness;\n"
        "   - destruction;\n"
        "   - limits;\n"
        "   - interruption (concurrent callers, retry after partial failure, crash midway);\n"
        "   - trust boundary (who may call, what is validated, which access checks ownership).\n",
    ],
    "plugins/crank-lite/skills/crank-lite/BRAINSTORM.md": ["](PROTOTYPE.md)", "](PILOT.md)"],
    "plugins/crank/skills/crank/PROTOTYPE.md": ["until the plan's execution finishes", "](PILOT.md)"],
    "plugins/crank-lite/skills/crank-lite/PROTOTYPE.md": ["until the plan's execution finishes", "](PILOT.md)"],
    "plugins/crank/skills/crank/ARTIFACT-HOME.md": ["until the plan's execution finishes"],
    # crank-health's steps run its bundled scanner; a rewrite that drops a command strands the script
    "plugins/crank/skills/crank-health/SKILL.md": [
        "<this skill's directory>/scripts/health.py",
        "`health.py scan",
        "`health.py verdict`",
        "`health.py grade <run-dir>`",
        "`health.py rerun <run-dir>",
        "`health.py finish <run-dir>`",
    ],
}

# Brief prose states what the agent does, with no cost justification.
COST_PATTERN = re.compile(r"token|budget|cheaper|expensive|bloat|context window", re.I)

# Cross-harness prose carries no Claude-only preprocessing.
HARNESS_PATTERNS = [
    re.compile(r"\$\{CLAUDE_"),
    re.compile(r"\$ARGUMENTS"),
    re.compile(r"^!`", re.M),
]

# Reference files copied by hand into every skill that needs them, per
# CLAUDE.md -> Cross-harness plugins: name -> the directory holding the canonical.
CANONICAL = {
    "SUBAGENT-TIERS": "plugins/crank/skills/crank",
    "VOCABULARY": "plugins/crank/skills/crank",
    "GRILLING": "plugins/crank/skills/crank",
    "DOMAIN-DOCS": "plugins/crank/skills/crank",
    "READBACK": "plugins/crank/skills/crank",
    "PILOT": "plugins/crank/skills/crank",
    "ARTIFACT-HOME": "plugins/crank/skills/crank",
    "STAGES": "plugins/crank/skills/crank",
    "TEST-PRUNE": "plugins/crank/skills/crank-test-prune",
    "INTERVIEW": "plugins/crank-lite/skills/crank-lite",
}

SKILL_DIRS = [
    "plugins/crank/skills",
    "plugins/crank-lite/skills",
    "plugins/crank-micro/skills",
    "plugins/crank-wizard/skills",
]

# Prose that points into another file by heading, resolved against the headings of the
# file beside the pointer: `FILE.md → Heading`, the `Heading` section(s) of [FILE.md],
# and FILE.md's Heading section.
ARROW_POINTER = re.compile(r"`?\b([A-Z][A-Z0-9_-]*\.md)`?\]?(?:\([^)\s]*\))? → (?:\*\*|`)?([^\n]+)")
SECTION_OF_POINTER = re.compile(r"((?:`[^`\n]+`(?:,| and| or)? ?)+) sections? (?:of|in) \[?`?([A-Z][A-Z0-9_-]*\.md)")
POSSESSIVE_POINTER = re.compile(r"`?\b([A-Z][A-Z0-9_-]*\.md)`?'s `?([A-Z][^`\n]*?)`? section\b")
HEADING = re.compile(r"^#{1,6}\s+(.+?)\s*#*\s*$", re.M)

# The crank-wizard skill ships a compilable Go template; a wizard generator
# whose own template does not compile is the failure this gate exists to catch.
TEMPLATE_DIR = "plugins/crank-wizard/skills/crank-wizard/template"

# The crank-health skill ships the scanner its steps run; its tests need no network
# and no analyzer, so a broken scanner fails here instead of in a user's repo.
HEALTH_TESTS = "plugins/crank/skills/crank-health/scripts/tests"

# The crank-pilot plugin's tests start loopback servers on OS-assigned ports and
# need no network, so a broken command or page server fails here.
PILOT_TESTS = "plugins/crank-pilot/tests"

# The crank-pilot page's tests run on Node against jsdom, which `pnpm install --frozen-lockfile` installs
# (docs/adr/0006-page-tests-run-on-node-and-jsdom.md).
PAGE_TESTS = "plugins/crank-pilot/tests/page"

# The crank-pilot plugin's lint, format, type, dead-code and complexity tools. The
# Python ones live in the plugin's own uv venv (`uv sync --locked`), the JS ones in
# the repo root's node_modules (`pnpm install --frozen-lockfile`); the plugin holds
# no package.json (docs/adr/0007-pilot-dev-tools-stay-out-of-the-plugin-manifest.md).
PILOT_DIR = "plugins/crank-pilot"

# The agent-effort mod runs against an engine API that changes between Claude
# Code releases, so the installed engine checks it on every gate run.
MOD_DIR = "plugins/agent-effort"


def read(rel):
    path = ROOT / rel
    if not path.is_file():
        return None
    return path.read_text(encoding="utf-8")


def check_sites(failures):
    for rel in SITES:
        text = read(rel)
        if text is None:
            failures.append(f"FAIL {rel}: file is missing")
            continue
        for literal in (
            BATCH_LITERALS
            + READ_LITERALS.get(rel, [])
            + APPLY_LITERALS.get(rel, [])
            + FLAG_LITERALS.get(rel, [])
        ):
            if literal not in text:
                failures.append(f"FAIL {rel}: missing literal {literal!r}")
        cost = COST_PATTERN.findall(text)
        if cost:
            failures.append(f"FAIL {rel}: cost vocabulary appears {len(cost)} time(s): {sorted(set(m.lower() for m in cost))}")
        for pattern in HARNESS_PATTERNS:
            hits = pattern.findall(text)
            if hits:
                failures.append(f"FAIL {rel}: Claude-only preprocessing {pattern.pattern!r} appears {len(hits)} time(s)")


def check_presence(failures):
    for rel, literals in PRESENCE_LITERALS.items():
        text = read(rel)
        if text is None:
            failures.append(f"FAIL {rel}: file is missing")
            continue
        for literal in literals:
            if literal not in text:
                failures.append(f"FAIL {rel}: missing literal {literal!r}")
            # A literal that is a relative link also promises its target beside the file.
            elif literal.startswith("](") and literal.endswith(")"):
                target = f"{os.path.dirname(rel)}/{literal[2:-1]}"
                if read(target) is None:
                    failures.append(f"FAIL {rel}: links {literal[2:-1]}, which is missing")


def check_sync(failures):
    """Every reference a skill links must be present and byte-identical to its canonical.

    A skill owes a copy of every reference any of its own markdown files links.
    Expectation comes from the link, not from the file being there, so deleting a
    copy fails the gate instead of silently dropping its check. A link inside a
    reference file does not count: a skill whose own prose drops its link to a
    reference fails even while another reference still links it.
    """
    for skills_dir in SKILL_DIRS:
        for skill in sorted((ROOT / skills_dir).iterdir()):
            if not skill.is_dir():
                continue
            body = "".join(
                f.read_text(encoding="utf-8", errors="replace")
                for f in sorted(skill.glob("*.md"))
                if f.stem not in CANONICAL
            )
            for name, canonical_dir in CANONICAL.items():
                copy_rel = f"{skills_dir}/{skill.name}/{name}.md"
                if copy_rel == f"{canonical_dir}/{name}.md":
                    continue
                copy = read(copy_rel)
                linked = f"]({name}.md)" in body
                if copy is None:
                    if linked:
                        failures.append(f"FAIL sync {copy_rel}: a skill file links it, but the copy is missing")
                    continue
                if not linked:
                    failures.append(f"FAIL sync {copy_rel}: a copy no link in this skill reaches")
                canonical = read(f"{canonical_dir}/{name}.md")
                if canonical is None:
                    failures.append(f"FAIL sync: canonical {canonical_dir}/{name}.md is missing")
                elif copy != canonical:
                    failures.append(f"FAIL sync {copy_rel}: differs from {canonical_dir}/{name}.md")


def headings_of(text):
    """Each heading's text, without markup or a leading step number."""
    return {re.sub(r"^\d+\.\s+", "", h.replace("**", "").replace("`", "")) for h in HEADING.findall(text)}


def check_pointers(failures):
    """Every prose pointer to a section must name a heading its target file still has."""
    for skills_dir in SKILL_DIRS:
        for path in sorted((ROOT / skills_dir).glob("*/*.md")):
            text = path.read_text(encoding="utf-8")
            rel = path.relative_to(ROOT)
            pointers = [(f, t, True) for f, t in ARROW_POINTER.findall(text)]
            pointers += [(f, n.strip(" ,"), False) for names, f in SECTION_OF_POINTER.findall(text)
                         for n in re.findall(r"`([^`]+)`", names)]
            pointers += [(f, t, False) for f, t in POSSESSIVE_POINTER.findall(text)]
            for target, wanted, is_prefix in pointers:
                target_text = read(f"{rel.parent}/{target}")
                if target_text is None:
                    failures.append(f"FAIL pointer {rel}: points into {target}, which is missing beside it")
                    continue
                wanted = wanted.lstrip("#").strip().replace("**", "").replace("`", "")
                heads = headings_of(target_text)
                if is_prefix:
                    found = any(re.match(re.escape(h) + r"(?![\w-])", wanted) for h in heads)
                else:
                    found = wanted in heads
                if not found:
                    shown = re.split(r"[,.;:()\[]", wanted)[0].strip()
                    failures.append(f"FAIL pointer {rel}: {target} has no heading matching {shown!r}")


def check_template(failures):
    """The wizard template must pass vet and compile for both shipped OSes."""
    tdir = ROOT / TEMPLATE_DIR
    if not tdir.is_dir():
        failures.append(f"FAIL {TEMPLATE_DIR}: directory is missing")
        return
    runs = [
        (["go", "vet", "./..."], {}),
        (["go", "build", "-o", os.devnull, "."], {}),
        (["go", "build", "-o", os.devnull, "."], {"GOOS": "windows"}),
    ]
    for cmd, extra_env in runs:
        label = " ".join([f"{k}={v}" for k, v in extra_env.items()] + cmd)
        try:
            proc = subprocess.run(
                cmd, cwd=tdir, env={**os.environ, **extra_env},
                capture_output=True, text=True,
            )
        except FileNotFoundError:
            failures.append(f"FAIL {TEMPLATE_DIR}: go toolchain not found, template unverified")
            return
        if proc.returncode != 0:
            tail = (proc.stderr or proc.stdout).strip().splitlines()[-5:]
            failures.append(f"FAIL {TEMPLATE_DIR}: {label}: " + " | ".join(tail))


def check_unittests(failures, directory):
    proc = subprocess.run(
        [sys.executable, "-m", "unittest", "discover", "-s", directory],
        cwd=ROOT, capture_output=True, text=True,
    )
    if proc.returncode != 0:
        tail = [line for line in proc.stderr.strip().splitlines() if line.strip()][-6:]
        failures.append(f"FAIL {directory}: " + " | ".join(tail))


def check_node_tests(failures, directory):
    if not (ROOT / "node_modules" / "jsdom").is_dir():
        failures.append("FAIL page tests: run pnpm install --frozen-lockfile first")
        return
    try:
        proc = subprocess.run(
            ["node", "--import", f"./{directory}/hooks.js", "--test", "--test-force-exit", f"{directory}/*.test.js"],
            cwd=ROOT, capture_output=True, text=True,
        )
    except FileNotFoundError:
        failures.append(f"FAIL {directory}: node not found, page tests unverified")
        return
    if proc.returncode != 0:
        tail = [line for line in proc.stdout.strip().splitlines() if line.strip()][-6:]
        failures.append(f"FAIL {directory}: " + " | ".join(tail))


def check_tool(failures, label, argv, cwd, env=None, focus=None):
    """Run one tool; a non-zero exit or a missing binary is a FAIL line naming it.
    With `focus`, the line carries each output line holding it plus the line after
    (the finding's location) instead of the output's last six lines."""
    try:
        proc = subprocess.run(
            argv, cwd=cwd, env={**os.environ, **(env or {})},
            capture_output=True, text=True,
        )
    except FileNotFoundError:
        failures.append(f"FAIL crank-pilot {label}: {argv[0]} not found")
        return
    if proc.returncode != 0:
        lines = (proc.stdout + "\n" + proc.stderr).splitlines()
        lines = [line.strip() for line in lines if line.strip()]
        picked = [
            kept
            for i, line in enumerate(lines)
            if focus and focus in line
            for kept in lines[i : i + 2]
        ]
        failures.append(
            f"FAIL crank-pilot {label}: " + " | ".join(picked or lines[-6:])
        )


def check_pilot_tools(failures):
    """crank-pilot must pass every pinned tool and keep both lockfiles current."""
    plugin = ROOT / PILOT_DIR
    js_bin = ROOT / "node_modules" / ".bin"
    venv_bin = plugin / ".venv" / "bin"
    if (js_bin / "oxlint").exists():
        check_tool(failures, "pnpm lockfile", ["pnpm", "install", "--frozen-lockfile", "--offline", "--lockfile-only"], ROOT)
        js = [
            ("oxlint", [str(js_bin / "oxlint"), "--deny-warnings", PILOT_DIR], ROOT, None, None),
            ("prettier", [str(js_bin / "prettier"), "--check", "."], plugin, None, None),
            ("tsc", [str(js_bin / "tsc"), "--noEmit", "-p", f"{PILOT_DIR}/tsconfig.json"], ROOT, None, None),
            ("knip", [str(js_bin / "knip"), "--no-progress"], ROOT, None, None),
            ("fallow health", [str(js_bin / "fallow"), "health", "--root", PILOT_DIR, "--no-cache", "-q"], ROOT, None, None),
            ("fallow dead-code", [str(js_bin / "fallow"), "dead-code", PILOT_DIR, "--no-cache", "-q"], ROOT, None, None),
            # aislop prints its findings first and a repair-plan footer last.
            ("aislop", [str(js_bin / "aislop"), "scan", PILOT_DIR], ROOT, {"AISLOP_NO_TELEMETRY": "1"}, "[ERROR]"),
        ]
        for label, argv, cwd, env, focus in js:
            check_tool(failures, label, argv, cwd, env, focus)
    else:
        failures.append("FAIL crank-pilot JS tools: run pnpm install --frozen-lockfile first")
    if (venv_bin / "ruff").exists():
        check_tool(failures, "uv lockfile", ["uv", "lock", "--check", "--offline"], plugin)
        py = [
            ("ruff check", ["ruff", "check"]),
            ("ruff format", ["ruff", "format", "--check"]),
            ("pyright", ["pyright"]),
            ("vulture", ["vulture"]),
            ("complexipy", ["complexipy", "--failed"]),
        ]
        for label, (tool, *args) in py:
            check_tool(failures, label, [str(venv_bin / tool), *args], plugin)
    else:
        failures.append("FAIL crank-pilot Python tools: run uv sync --locked in plugins/crank-pilot first")


def validate_findings(stdout):
    """Each error and warning in a `claude plugin validate --json` report."""
    try:
        report = json.loads(stdout)
        return [
            f"{Path(part['file']).name} {found.get('path', '')}: {found['message']}"
            for part in [report["manifest"], *report["contents"]]
            for found in part["errors"] + part["warnings"]
        ]
    except (ValueError, KeyError, TypeError):
        return []


def check_mod(failures):
    """The mod must validate with no warning and pass its tests on the installed engine."""
    try:
        validated = subprocess.run(
            ["claude", "plugin", "validate", MOD_DIR, "--strict", "--json"],
            cwd=ROOT, capture_output=True, text=True,
        )
        tested = subprocess.run(
            ["claude", "plugin", "test", MOD_DIR],
            cwd=ROOT, capture_output=True, text=True,
        )
    except FileNotFoundError:
        failures.append(f"FAIL {MOD_DIR}: claude CLI not found, mod unverified")
        return
    if validated.returncode != 0:
        found = validate_findings(validated.stdout)
        shown = f"{found[0]} ({len(found)} in all)" if found else " | ".join((validated.stderr or validated.stdout).strip().splitlines()[-3:])
        failures.append(f"FAIL {MOD_DIR}: claude plugin validate --strict: {shown}")
    if tested.returncode != 0:
        output = (tested.stdout + tested.stderr).splitlines()
        failed = [line for line in output if line.startswith("(fail)")] or [line for line in output if line.strip()][-3:]
        failures.append(f"FAIL {MOD_DIR}: claude plugin test: " + " | ".join(failed))


def main():
    failures = []
    check_sites(failures)
    check_presence(failures)
    check_sync(failures)
    check_pointers(failures)
    check_template(failures)
    check_unittests(failures, HEALTH_TESTS)
    check_unittests(failures, PILOT_TESTS)
    check_node_tests(failures, PAGE_TESTS)
    check_pilot_tools(failures)
    check_mod(failures)
    for line in failures:
        print(line)
    print(f"{len(failures)} failure(s)")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
