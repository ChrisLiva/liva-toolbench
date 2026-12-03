# Readback protocol

1. **Open the readback** once the artifact is written and any adversarial review's edits are in the file. The interview settled every decision but those the review leaves to the user. Land each such decision's recommendation in the file before you send, so the file already holds what the user accepts by moving on.
2. **Send the readback message** below. It ends the phase: it waits for no approval, and running its next-step command accepts each listed recommendation. (per project decision: the readback no longer waits for "done", because 0 of 11 crank-lite readbacks brought a change and four were approved within 10 seconds, while a reply with changes still lands below, 2026-12-02.)
3. **Fold in feedback** below when the user replies with anything other than the next step.

In interactive mode the page's readback keeps its approve or changes verdict, and the interactive-mode reference says how each lands.

## The readback message

Send the whole artifact as one message, compressed, in this order:

- **Lead with what is open and what the review changed.** List each finding the review left as a decision, such as one marked `decision` in its findings file, with your recommendation as landed and the text it replaced or the option it beat. Then state the review's counts as landed, left as decisions, and refuted, where a review ran. A glossary or ADR question riding the readback is listed here as a question with its text, and only the user's yes writes it: the next-step command accepts the recommendations, never a glossary or ADR write. With nothing open and no review, say so in one line.
- **Then what the artifact commits to and what it cuts**, as a short lead above the items.
- **Walk every section in the artifact's order** as its items, one line each: the decisions, criteria, cuts, tasks, and rows themselves. A section copied unchanged from the previous phase's artifact, and the Grounding section, each get one line: its name and item count.
- **Show each judgment call beside the option it beat**, and tag each item the review added or rewrote `(review)`.
- **Draw what reads better as a picture**: an interface, flow, or logic as pseudo-code, a call graph, or a small ASCII diagram (chat renders mermaid as raw text).
- **End on the phase's hand-off**, closing on its next-step command and one line: running it accepts each recommendation above; reply with changes first to amend any item.

Before sending, check the message: could the user strike or amend a specific item from it? A message that invites only "sounds good" describes the artifact; rewrite it as items.

## Fold in feedback

Sort each reply:

- **The next-step command, or "continue"**, accepts the artifact as it stands in the file.
- **A question** about an item gets an answer in chat, then the same ending.
- **A change the user states outright**, such as strike this, reword that, or add this criterion, goes to one standard-tier subagent, resolved like this skill's other standard-tier dispatches, with the brief below.
- **A change with more than one defensible landing** is a decision: ask it as one interview round, then dispatch the answer.

<brief>
Apply the user's feedback below to the artifact at `<artifact-path>`. The feedback is settled; land exactly what it asks.

1. Read the artifact in full.
2. Land each change everywhere the artifact states the item it touches, so no two sections disagree: a struck acceptance criterion also takes the rows and lines that prove only it. A change that forces a decision the feedback does not make stays unlanded and comes back as a question.

Feedback, verbatim: <the user's reply>

Return one line per edit, `<section>: <old> → <new>`, then any question.
</brief>

When the subagent returns, send one message with its edits and any question it raised, ending as the readback message ends.
