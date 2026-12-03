# Prototype

A prototype is throwaway code that answers one question. State that question in one line before you build.

Build 3 **variants**, 5 at most, that differ in structure: layout, information hierarchy, primary affordance, or the shape of the state model. Take the form the surface names:

- **Web or app UI**: one self-contained HTML file per variant that opens by double-click, behind an `index.html` switcher.
- **TUI**: one scratch program that cycles the variants on a key.
- **CLI output, help text, or flags**: fenced blocks in chat, one per variant, over one shared sample input.
- **Logic or a state model**: one small script per variant that runs the cases the question turns on and prints what happened.

Every file goes under `.crank/<slug>/prototype/`. Use the project's design tokens and sample values from its fixtures. Controls change local state only.

Hand the user the path and the one command that runs it, then ask for the **verdict**:

1. which variant wins;
2. what to take from the others;
3. what in the winner to leave out.

Record the verdict under the plan's Decisions with the winning variant's path. Each task that builds that surface names the path and the part of the verdict it builds.

Done when the user has answered all three, where "nothing" is an answer.
