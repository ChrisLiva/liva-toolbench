# Vocabulary

The crank and crank-lite skills use these terms with these meanings.

## Design language

- **Module** — anything with an interface and an implementation: a function, class, file, or larger slice.
- **Interface** — the full contract a caller must understand: signatures, invariants, ordering, errors, config.
- **Implementation** — everything behind the interface. Complexity moved here is hidden; complexity moved to the interface is not.
- **Depth** — how much an interface hides. A **deep** module exposes a small interface over substantial behavior; a **shallow** one exposes nearly as much as it hides. Depth lives in the interface, not the implementation: a deep module may hide many small parts, and a thin wrapper over a big library is shallow however many lines sit behind it.
- **Leverage / locality** — the two payoffs of depth. Callers get **leverage**: more behavior per unit of interface they must learn. Maintainers get **locality**: change, bugs, and knowledge concentrate in one place.
- **Deletion test** — imagine the module gone. If its complexity vanishes, it was a pass-through and shouldn't be its own piece; if that complexity reappears across many callers, the boundary earned its place.
- **Seam** — a place where behavior can be swapped without editing there; an interface's location, and the surface tests drive — the production node, endpoint, or entry point a real caller reaches.
- **Port / adapter** — a seam that crosses a dependency: the **port** is the interface, an **adapter** is a concrete fill (production HTTP/db vs. in-memory test double). Two adapters justify a port; one is just indirection.
- **Spaghetti growth** — a one-off conditional, flag, or special case bolted onto a flow the spec/plan never named. A design problem, not a style nit: route the behavior behind the module that owns the concept, or surface the spec gap.

## Verification language

- **Dead seam** — a verify step that drives a node, handler, or endpoint the production code never wires up. It passes with the feature absent, so it hides the gap.
- **Implementation-detail test** — a test coupled to *how* the code works instead of *what* it does: it mocks an internal collaborator, asserts on call counts or order, reaches a private method, or verifies through a back channel (reading the database directly) instead of the interface. It breaks on a behavior-preserving refactor and passes while behavior is broken. The opposite is a behavior test through the **seam**: input a real caller gives, output a real caller reads.
- **Rewrite test** — imagine the code under test rewritten in another language, behavior intact: a test earns its place only if it would still pass, and still fail on the same regression. What survives pins observable behavior through the **seam**; what dies was pinning the code's shape.
- **Journey test** — one test that walks a meaningful workflow end-to-end through a seam, carrying as many assertions as the journey needs. The unit of a minimal suite: a behavior met along the workflow is an assertion on its journey test, not a sibling one-assertion test rebuilding the same setup.
- **Redundant test** — a test that re-pins a behavior another test already pins at the same seam, judged suite-wide, not per file. The usual repair merges it into the **journey test** already passing through that behavior; between true duplicates, the test at the truer seam survives.
- **Tracer bullet / vertical slice** — one test, then the minimal code that passes it, then the next, each test shaped by what the last cycle revealed: `test A → impl A → test B → impl B`. Its opposite, a **horizontal slice**, writes every test before any implementation; it pins *imagined* behavior (data shapes, signatures) and yields tests that pass when behavior breaks.
- **Oracle** — the authority for what code must output: exact input → expected output pairs, known-good examples, a naive reference implementation, a round-trip inverse (parse, then print back), or an invariant that must hold. An oracle earns trust the way a test does: watch the check fail once, against the tree without the change, before believing its pass.
- **Probe** — a throwaway deterministic check that settles one factual question about the code: a script running the real function on known inputs, a row-count query before and after a migration, a static-analysis run scoped to the changed files. A probe ends in an assertion that exits non-zero on failure and takes its expected values from a named **oracle**, carrying that oracle's falsification. Probes live in the OS temp dir, never the working tree, and are gone before the commit. Reach for one where no real seam exists for a committed test; a check worth keeping is a test at the seam.
- **Anchor** — how a brief, spec, plan, or grounding entry cites code: the repo-relative path and the symbol, each in its own backticks, joined by `→`, as `` `<path>` → `<symbol>` ``. `→` chains nested names, as in `` `src/repo.ts` → `UserRepo` → `update` ``, each name spelled exactly as the source spells it, never as a dotted `Class.method`. A symbol is a function, method, class, type, or constant name in code, a heading or a bold list label in markdown, or a key in JSON, YAML, or TOML. When the name alone is not enough, take the fallback ladder in order: first, chain names until the anchor is unique in its file; second, the enclosing symbol plus a quoted source fragment, as `` `<path>` → `<symbol>`, at `<fragment>` ``; third, only when neither exists, `` `<path>:<line>` (no symbol) ``; the `(no symbol)` suffix is part of the form. Prose takes the same ladder: a markdown edit cites its heading chain and quotes the fragment it targets. A claim about a whole file, such as its existence or a count over it, cites the bare `` `<path>` ``.

## Code language

- **One home** — a list of values, a bound, a format or regex, a path layout, a message, or a helper that two places need is written once, and the other place reads it. Search for a value before typing it; a second copy is a finding even while the two still agree.
- **Speculative generality** — a parameter every caller passes the same value, a generic with one caller, a variant nothing constructs, or a field written and never read.
- **Plan residue** — a plan, spec, task, criterion, decision-date, or session reference in code, a comment, a test title, or a doc, such as `Behavior 3:`, `Task 5`, `criterion 48`, or a pointer to an effort's own files. A test is named for the behavior it pins. An ADR citation is exempt.
- **Restating comment** — a comment or docstring that restates a name, a signature, or the next line, repeats an explanation given elsewhere, or hard-codes a value a constant owns. A comment states a constraint the code cannot show, once, where it is owned, and names the constant rather than its value.
- **Falsified prose** — a doc, comment, or instruction-file line the diff made untrue. Search for each symbol the diff renamed, moved, or re-signed and each version string it changed, and read what surrounds each hit.
- **Silenced check** — an added ignore tag, cast, config relaxation, or "known gap" entry that quiets a check without fixing its cause.
- **Site / class** — for a defect whose cause is code a search can find, such as a condition, a call, a literal, or a missing guard, run a repo-wide search before treating it as a one-off: only the search shows whether it is a repeatable mistake. The search covers:
  - the code itself;
  - when the cause is a value written where another is expected, every writer to that destination, whatever symbol each one calls;
  - when the cause is a guard, cap, cache, or lookup on one of two paths that do the same job, its twin path.

  Read each hit and judge it against what the code around it promises (its name, its help or doc text, its tests, what its callers expect), not against the diff's task. Code that stood before the diff is not correct for having stood, so a hit on lines the diff did not touch gets the same probe. A hit where the same failure is reachable is a **site**; any other hit is not. A defect with a site beyond its own line gets a **class**: one phrase naming the mistake by what the code does, not the requirement it breaks, and the search as a single shell command whose output lists each hit as `file:line`, so whoever fixes the defect re-runs it unchanged. Every site is listed in the same finding, each as `file:line`, and a site on lines the diff did not touch is fixed with the rest. Every defect with a searchable cause gets the search, not only one the reviewer judges repeatable, because a second site on lines the diff never touched otherwise stays unfixed; the search reaches every writer and the twin path because a writer that never calls the searched symbol escapes a search for that symbol.
- **Security finding** — a defect found by reading the diff as an attacker would, following each value that arrives from outside the code's trust to where it lands. Each cites two `file:line` anchors, its cause and where it lands:
  - outside input reaching an interpreter unescaped (SQL, shell, markup, file path, deserializer): where the input enters, and the sink it reaches;
  - an entry point that acts without the authentication or ownership check its sibling entry points apply: that entry point, and the check its sibling applies;
  - a secret or personal data (a password, a credential, a key) written to a log, an error message, a URL, or the repo: where the value is read, and where it is written;
  - a protection the diff weakens: the changed line, and a path it no longer guards;
  - code fetched or installed from an unpinned or unverified source: the fetch or install line, and the line that runs what it fetched;
  - work superlinear in the size of outside input, such as a nested loop over it or a backtracking regex run on it: where the input enters, and the loop or pattern.

  No security finding: hardening with no reachable path, a missing rate limit, a risk that exists only in test fixtures, and input from a caller the code already trusts.
