# Model check

What the `model check` row says and what to do with its two findings. The row is context for
test quality and never a grade: no `model-check` finding moves a letter, and test quality stays
`not assessed` (per project decision: like property tests, a model is context plus an offer,
and a letter for owning one would reward the file, not the guarantee, 2026-11-29). No analyzer
sees a race, a lost update or a double charge; a TLA+ model of the lock, lease or retry
protocol is the check that does, and TLC checks every interleaving the bounds allow.

The row comes in two kinds under one tool name. Each runnable model the repo commits gets its
own row, named by its path. Each scanned project gets one offer row, named plain `model check`.
A model's state never changes another model's row or any offer row.

## Reading the row

Offer row. Its state is `ok`, because it reads source files and needs no Java and no network.
Its metric reads `lock 3, cas 2 in non-test source` (the kinds that hit, with counts),
`no interleaving signal in non-test source`, or `a runnable model is committed`. A project
that crosses the threshold in [The signals](#the-signals) carries one finding,
`model-check/none`, anchored on the project's first manifest. The message names the kinds and
no file, so a reshuffled ranking never reads as new in `--pr` mode. The top three files, ranked
by distinct kinds and then hits, are the row's notes.

Model row. Read the state first:

| state | means |
| --- | --- |
| `ok`, no finding | TLC explored the model and found nothing wrong; the metric reads `N distinct states` |
| `ok`, finding `model-check/violated` | TLC found a counterexample: the message names the kind of violation (assumption, deadlock, invariant, liveness or assertion) and the property |
| `error` | TLC could not check the model: the detail is its first error line (a parse error, an evaluation error, a missing module); the jar failing its checksum is an `error` too. No finding, no task |
| `timeout` | the model outran its budget; rerun with `--budget-scale 3`, or tell the repo's owner the bounds are too large for a scan |
| `not-available` | no working Java runtime, or the TLC jar could not be fetched; the detail carries the install hint or the fetch error |
| `skipped` | the model is past the cap in [Runnable models](#runnable-models) |

Where to look: the notes of both kinds sit on the row in `summary/repo-wide.md` under
`## Notes` and in `results.json`; the counts (the metric text) sit in `results.json` too, and
in `grades.md`'s test-quality basis only when the row is among the first four reasons it lists
(a later one reads `… N more`). A violated model's full TLC output, the
counterexample included, is in `raw/<project>/` (`repo` for a model outside every project), in
the file named for the row.

## The signals

The offer reads each project's non-test source files and counts lines that look like a
protocol between concurrent actors. It executes nothing. Each language has its own table, and
every language also reads SQL, lease and heartbeat idioms.

- **Strong kinds** mark a shared resource whose protocol can be wrong: `lock`, `lease`, `cas`
  (compare-and-swap, optimistic versioning), `channel` and `rowlock` (database row locks).
- **Weak kinds** show concurrency without a protocol: spawned threads or tasks, queues, retries,
  transactions, state machines, atomics, races between futures, throttles, signals, idempotency
  keys and heartbeats.

A project gets the offer when it has at least two strong hits and at least two distinct kinds,
counted across all its languages. Comments and test files are skipped; a project with one
mutex and nothing else gets no offer, and one with ten spawned threads and no lock gets none
either. The C# table has no real hit behind it (per project decision: it ships unvalidated,
checked on synthetic lines only), so read a C# offer with more suspicion than the others. Rust
is not scanned: the inventory does not know it.

A signal is a reason to ask, not a finding about the code. Before you write the task, open the
top files and confirm the code does coordinate: a lock around a cache is not a protocol worth
modeling, and a lease another process renews is.

## Runnable models

A **runnable model** is a TLA+ module committed with a config file of the same stem beside it
(`Pass.tla` with `Pass.cfg`), both in scope. A `.cfg` with no module beside it is never run.
The scan skips a model under a directory named `test`, `tests`, `__tests__`, `e2e` or
`testing`, or under a snapshot directory, and runs the rest in path order, at most five per
scan; each further model is a `skipped` row naming the cap. A model under `spec/` or `specs/`
runs. Its finding carries the `test` flag, because the inventory's test-path rule counts those
directories as tests; the flag does not make it a test's finding, so a violated model there
still gets its task.

TLC runs on a temp copy of the model's directory holding only the regular `.tla` and `.cfg`
files, one worker, 60 seconds (per project decision: the model check runs in the quick profile
on a copy of only *.tla and *.cfg, because TLC v1.7.4 loads X.class from the model's directory
and has no flag to stop it, 2026-11-29). A module the model extends from another directory is
absent from the copy, so that model reads `error`; the fix is a model whose modules sit beside
it, and no override changes it.

TLC is pinned at v1.7.4 and its jar is fetched once per scan into scratch (per project
decision: TLC, the reference implementation, over everystate, 2026-11-29). With `--pr`, each
side fetches its own.

A project that owns a runnable model gets no offer, whatever its signals; when a runnable model
sits outside every scanned project, no project gets one.

## The offer task

A `model-check/none` finding becomes one plan task per project, placed after every graded task.
Open the top three files from the row's notes and read them, then write:

- the project and the three files, with the kinds each hit;
- up to two candidate promises, one sentence each, in the form "at most one holder of X at a
  time", "a retried Y never charges twice", "a lease nobody renewed is eventually released";
  take each from code you read, never from the kind's name alone;
- `Grade impact: none (an offer)`;
- `Verify:` `health.py rerun <run-dir> --tool "model check"`, which prints `0 advisory or
  dropped` for the project once its model is committed with its config and passes.

Writing the model is the user's call and a modeling task of its own. Never write one under
`--fix`; leave the task listed. Rule `--dropped` with the reason when the signals are not a
protocol (a lock around a cache, a retry around an idempotent read).

## The violated task

A `model-check/violated` finding always gets a task, and that task is first in the plan,
ahead of every graded one: a model that stopped holding says the design and the code disagree.

1. Read the counterexample from the raw file, not from the finding's message, and retell it as
   steps in the model's own vocabulary: the initial state, then each action in order, then
   the state where the property breaks. A deadlock names the state with no enabled action; a
   liveness violation names the loop it never leaves.
2. Open the code the model describes and ask which side is wrong. Either the code allows that
   interleaving and the fix is in the code, or the model describes a step the code cannot take
   and the fix is in the model. Put the question to the user with both answers and the
   evidence for each; do not choose silently.
3. `Grade impact: none`, and `Verify:` `health.py rerun <run-dir> --tool "model check"`, which
   prints `0 advisory or dropped` for the project once the model passes.

## A first model

For a user who accepts an offer, and for a plan task that says how:

1. **Pick the promise.** One property in a sentence a reviewer would nod at. A model that
   tries to say everything checks nothing.
2. **Model the steps.** One action per step the code takes between two points where another
   actor can run: take the lock, read the version, write, release. A step that cannot be
   interrupted is one action.
3. **Bound it.** Two or three actors, a handful of values, a short retry count. TLC checks
   every state inside the bounds, so small bounds finish in seconds and still find most protocol
   bugs.
4. **State the properties.** The promise as an invariant (nothing bad happens), plus a
   liveness property when something good must eventually happen. Name them in the config file.
5. **See it fail.** Break the protocol on purpose (drop the version check, release without
   holding) and confirm TLC reports a counterexample. A model that cannot fail proves nothing.
6. **Report at which bounds.** Say the number of actors and values the pass covers, and the
   state count. A pass at three actors is not a proof for thirty.

Commit the module with its config beside it, in a directory the scan does not skip.
