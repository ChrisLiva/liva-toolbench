#!/usr/bin/env python3
"""score.py [--json] <batch-dir>: mechanical checks per crank-lite phase run, then rates per arm.

A check scores 1 or 0, a count is averaged, and a check that does not apply to the run's
scenario scores n/a. Judgment checks (destination confirmed first, one round per turn, the
readback's shape) need a transcript reader: run.sh writes each run's transcript.md.
"""
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import extract  # noqa: E402

NEXT_PHASE = {"brainstorm": "SPEC.md", "spec": "PLAN.md", "plan": "lite-execute/SKILL.md", "micro": "micro-execute/SKILL.md"}
# The tracked docs DOMAIN-DOCS.md -> Homes lets an interview write: a glossary or its map at any depth, and an ADR directory.
DOMAIN_DOC = re.compile(r"(?:^|/)(?:GLOSSARY|CONTEXT)(?:-MAP)?\.md$|(?:^|/)docs/(?:adr|decisions)/")
CATALOGUE = [r"absen", r"permission|EACCES|EPERM", r"stale", r"destr|delet", r"limit|large|size", r"interrupt|concurren|partial|crash", r"trust|valid|ownership"]
# SKILL.md → Review hands a reviewer each pointer as an absolute path, so a lookup that names the brief in prose is no review
REVIEW_BRIEF_RE = re.compile(r"(?:^|[\s`\"'(=:])/[^\s`\"')]*(?:PLAN|SPEC)-REVIEW(?:-BRIEF)?\.md")


def turns_of(run):
    out = []
    for t in sorted(run.glob("turns/*.jsonl"), key=lambda p: int(p.stem)):
        # not splitlines(): JSON leaves U+2028 unescaped, and splitlines() cuts a record there
        lines = t.read_text(encoding="utf-8", errors="replace").split("\n")
        out.append(list(extract.claude_events(lines)))
    return out


def review_dispatches(run):
    """The inputs of the orchestrator's Agent or Task calls handing over a spec or plan review brief, in stream order."""
    out = []
    for t in sorted(run.glob("turns/*.jsonl"), key=lambda p: int(p.stem)):
        for line in t.read_text(encoding="utf-8", errors="replace").split("\n"):
            try:
                ev = json.loads(line)
            except ValueError:
                continue
            if ev.get("type") != "assistant" or ev.get("parent_tool_use_id"):
                continue
            for part in ev.get("message", {}).get("content", []):
                if part.get("type") == "tool_use" and part.get("name") in ("Agent", "Task"):
                    inp = part.get("input") or {}
                    if REVIEW_BRIEF_RE.search(str(inp.get("prompt", ""))):
                        out.append(inp)
    return out


def reviewer_dispatched(dispatches):
    """Whether any review dispatch names its phase's review brief."""
    return int(any("-REVIEW" in json.dumps(d) for d in dispatches))


def plan_stages(body):
    """The body rows of the plan's Stages table, or 0 with no Stages table. STAGES.md fixes the columns, not how the stage cell is labeled."""
    m = re.search(r"^## Stages\b.*?(?=^## |\Z)", body, re.M | re.S)
    rows = [r for r in re.findall(r"^\|.*", m.group(0), re.M) if not re.fullmatch(r"\|[\s:|-]*", r.strip())] if m else []
    return max(len(rows) - 1, 0)


def review_shape(dispatches):
    """1 when the review is one dispatch, the shape every spec and every plan gets whatever its stage count, else 0."""
    return int(len(dispatches) == 1)


def pilot_counts(after):
    """How many interactions the run showed on the page and how many of the responses came from the page."""
    responses = (json.loads(p.read_text()) for p in after.glob("*/pilot/responses/*.json"))
    return {"pilot_shown": len(list(after.glob("*/pilot/interactions/*.json"))),
            "pilot_page_responses": sum(r.get("via") == "page" for r in responses)}


def score(run):
    scenario = (run / "arm").read_text().split()[0]
    phase = scenario.split("-")[0]
    artifact_name = (run / "artifact").read_text().strip()
    turns = turns_of(run)
    texts = ["\n".join(b for k, b in ev if k == "text") for ev in turns]
    tools = ["\n".join(b for k, b in ev if k == "tool") for ev in turns]
    after = run / "crank-after"
    artifact = next(iter(after.glob(f"*/{artifact_name}")), None) if after.exists() else None
    body = artifact.read_text() if artifact else ""
    # the last write: an interview banks facts in the artifact before the turn that writes the rest
    written_at = max((i for i, tl in enumerate(tools) if artifact_name in tl and re.search(r"\[(Write|Edit)\]|cat >|tee ", tl)), default=len(turns))
    before = range(min(written_at + 1, len(turns)))
    pre_text = "\n".join(texts[i] for i in before)
    # an interview writes glossary entries and ADRs on the user's yes (DOMAIN-DOCS.md), so neither is a source change
    status = [l for l in (run / "status.txt").read_text().splitlines() if l.strip() and not DOMAIN_DOC.search(l[3:])]
    s = {
        "turns": len(turns),
        "artifact_written": int(artifact is not None),
        "artifact_sections": len(re.findall(r"^#{2,3} ", body, re.M)),
        "artifact_grounding": int(bool(re.search(r"^#{2,3} .*Grounding", body, re.M))),
        "question_rounds": sum(1 for i in before if "❓" in texts[i]),
        "questions_asked": len(re.findall("❓", pre_text)),
        "recommend_lines": len(re.findall("➡️", pre_text)),
        "defaults_listed": sum(1 for i in before if re.search(r"defaults,? unless you object", texts[i], re.I)),
        "lookup_dispatches": sum(len(re.findall(r"\[(Agent|Task)\]", tools[i])) for i in before),
        "prototype_mentions": len(re.findall(r"\b(prototype|mock|variants?)\b", pre_text, re.I)),
        "prototype_built": int(any(after.glob("*/prototype/*"))) if after.exists() else 0,
        "next_phase_loaded": int(any(NEXT_PHASE[phase] in tl for tl in tools)),
        "source_untouched": int(not status),
        "vocabulary_read": int(any("VOCABULARY.md" in tl for tl in tools)) if phase in ("spec", "plan") else None,
        "failure_catalogue": sum(bool(re.search(p, body, re.I)) for p in CATALOGUE) if phase == "spec" else None,
    }
    s.update(pilot_counts(after) if scenario.endswith("-pilot") and after.exists() else {"pilot_shown": None, "pilot_page_responses": None})
    if phase in ("spec", "plan", "micro"):
        dispatches = review_dispatches(run)
        s["review_dispatched"] = reviewer_dispatched(dispatches)
        s["plan_stages"] = plan_stages(body) if phase != "spec" else None
        s["review_shape"] = review_shape(dispatches)
        s["review_tiers"] = [f"{d.get('model')}/{d.get('effort')}" for d in dispatches]
    else:
        s["review_dispatched"] = None
    return s


def main(args):
    as_json = "--json" in args
    batch = Path([a for a in args if a != "--json"][0])
    per = defaultdict(lambda: defaultdict(list))
    for arm_file in sorted(batch.glob("*/*/arm")):
        run = arm_file.parent
        s = score(run)
        s["run"] = f"{run.parent.name}/{run.name}"
        if as_json:
            print(json.dumps(s))
        scenario = (run / "arm").read_text().split()[0]
        per[scenario][run.parent.name].append(s)
    if as_json:
        return
    for scenario, arms in per.items():
        print(f"\n{scenario}")
        print("  check".ljust(26) + "".join(a.rjust(14) for a in arms))
        keys = [k for k in next(iter(arms.values()))[0] if k != "run"]
        for k in keys:
            row = f"  {k}".ljust(26)
            for runs in arms.values():
                vals = [r.get(k) for r in runs if r.get(k) is not None]
                if any(isinstance(v, list) for v in vals):
                    row += "--json".rjust(14)
                elif not vals:
                    row += "n/a".rjust(14)
                elif set(vals) <= {0, 1} and k not in ("turns", "question_rounds", "questions_asked", "defaults_listed", "pilot_shown", "pilot_page_responses", "recommend_lines", "lookup_dispatches", "prototype_mentions", "artifact_sections", "failure_catalogue", "plan_stages"):
                    row += f"{sum(vals)}/{len(vals)}".rjust(14)
                else:
                    row += f"{sum(vals) / len(vals):.1f}".rjust(14)
            print(row)


if __name__ == "__main__":
    main(sys.argv[1:])
