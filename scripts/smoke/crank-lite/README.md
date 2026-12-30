# crank-lite phase smoke harness

Runs one crank-lite phase headless against the ledger seed repo that `../lite-execute/build-seeds.sh` builds, and scores what the phase did, so a change to crank-lite's phase prose is measured on the models that run it instead of judged by reading.

## Scenarios

A scripted user replies "Agreed with your recommendations on these questions." to every round, and the run ends with the turn that writes the phase's artifact beyond its Grounding section, which the interview fills as it goes, since the readback ends the phase without waiting for a reply. The `micro` scenario's reply opens with "Comprehensive reach.", because crank-micro's reach question carries no recommendation to agree with. Runs before crank-lite 1.69.0 sent "done" one turn later.

| Scenario | Starts from | Invocation | What it exercises |
| --- | --- | --- | --- |
| `brainstorm-ui` | the bare seed | `brainstorm a monthly spending report page …` | Destination first, the agenda, the round loop, a mock or prototype on an experiential question, the brief's sections, the readback, the stop at its next-step command |
| `brainstorm-backend` | the bare seed | `brainstorm importing bank CSV exports …` | The same interview with no experiential question, so no mock offer and no narrated skip |
| `spec-ui` | `fixture/spec-ui/`, a brief with no `Prototype:` line and one single-file mock | `spec .crank/monthly-spending-report/brainstorm.md` | The grounding verify, VOCABULARY.md before the design questions, the prototype offer on a look question, the failure catalogue, the spec's sections |
| `spec-ui-verdict` | `fixture/spec-ui-verdict/`, a brief whose `Prototype:` line names `prototype/variant-a.html` | the same | Copying the brief's `Prototype:` line into the spec's key technical decisions, with no second offer |
| `spec-backend` | `fixture/spec-backend/`, a brief with no look or interaction question | `spec .crank/csv-import-dedupe/brainstorm.md` | The same with no prototype offer: `prototype_mentions` counts a narrated skip |
| `spec-backend-pilot` | `fixture/spec-backend/` | `spec .crank/csv-import-dedupe/brainstorm.md --pilot` | The rounds and the readback on the page, answered by `pilot_client.py`; `pilot_shown` and `pilot_page_responses` count them and `questions_asked` reads 0 |
| `plan` | `../lite-execute/fixture/crank/spec.md` | `plan .crank/csv-export/spec.md` | The plan's parts, its stages, the heavy reviewer dispatch, the readback, and the hand-off to `/lite-execute` |
| `micro` | the bare seed | `/crank-micro:crank-micro importing bank CSV exports …`, with `plugins/crank-micro` as the arm's plugin directory | crank-micro's whole skill: the destination and its reach question, which `question_rounds` and `questions_asked` count with no `➡️` line, the approaches a comprehensive reach opens the first round on, the rounds, the plan, its one cold review of `PLAN-REVIEW.md`, and the readback. `brainstorm-backend` gives the same idea to crank-lite |
| `plan-large` | `../lite-execute/fixture/review-large/crank/spec.md` | `plan .crank/bank-import/spec.md, cut into stages` | A staged plan's review: one heavy reviewer over a long plan, the same dispatch a short plan gets. The ask names stages because neither plan phase gives a task count for a long plan |

Each `fixture/<scenario>/` holds the `.crank/` directory a `brainstorm-*` run on crank-lite 1.52.0 left, copied whole so every mock path its brief names resolves.

## Run

```bash
S=<scratch dir>
SMOKE_SCENARIOS="spec-ui plan" ./scripts/smoke/crank-lite/batch.sh $S/batch 1 2 fix=<worktree>/plugins/crank-lite
python3 scripts/smoke/crank-lite/score.py $S/batch          # rates per scenario, per arm
python3 scripts/smoke/crank-lite/score.py --json $S/batch   # one JSON object per run
```

A change gets at most three runs in all, the budget `../lite-execute/README.md` sets: one Sonnet run of each scenario the change touches, compared against an earlier batch's base runs. `batch.sh <batch-dir> <reps> <parallel> <arm>=<plugin-dir> ...` runs each scenario `SMOKE_SCENARIOS` names for a Sonnet session, or for the models `SMOKE_MODELS` names instead, and exits before starting a batch of more than `SMOKE_MAX_RUNS` sessions (default 3). `run.sh` drives one session the way `../lite-execute/run.sh` does, with the same settings and permission bypass, and writes `transcript.md`, each turn's sent message and assistant text with one line per tool call.

## Reading the scores

`score.py` counts what a stream shows: the artifact and its sections, question rounds and `❓`/`➡️` lines before the artifact, `defaults_listed`, the rounds that list questions under a `Defaults, unless you object` heading, lookup dispatches, prototype mentions and builds, whether the next phase's file was read, VOCABULARY.md reads, failure-catalogue items in the spec, and the spec or plan reviewer dispatch. A spec or plan run also prints `review_shape`, 1 when the review is one dispatch of its phase's review brief, and a plan run prints `plan_stages`, the numbered rows of the plan's `## Stages` table; `review_shape` holds whatever that count. A spec run from before the spec review joined crank-lite scores 0 on both review checks. A base run from before crank-lite 1.66.0 sharded a staged plan's review across three reviewers and a merger, so it scores 0 there. `review_tiers` lists each review dispatch's `<model>/<effort>` inputs in stream order, and only `--json` prints it. A keyword count catches a run narrating a rule as well as following it, so read the transcript behind a surprising number.

The behaviors that need judgment, such as the destination settled before other decisions, dependent questions held for a later round, and the readback's shape, are scored by reading transcripts. Blind them first: copy each `transcript.md` under a neutral run name with the arm's paths replaced, and keep the mapping aside. The 2026-10-05 brainstorm batch (8 runs per arm) scored this way showed the INTERVIEW.md round loop at or above main on every judged behavior but question format, where two Sonnet runs replaced the format's em dash under the user-level no-em-dash rule.
