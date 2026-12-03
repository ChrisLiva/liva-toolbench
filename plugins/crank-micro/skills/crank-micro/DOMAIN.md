# Domain docs

The glossary and the ADRs are tracked files that outlive the plan. Each write follows the user's yes to the question that proposed it, and the question shows the text as it would be written.

## Glossary

Home: the repo's existing glossary (`GLOSSARY.md` or `CONTEXT.md`), or a new `GLOSSARY.md` at the root with the first entry. An existing glossary keeps its shape. A new one takes this:

```markdown
**Order**:
A Customer's request for goods, fixed once placed.
_Avoid_: purchase, transaction
```

- One word per concept: pick the best of the words in use and list the rest under `_Avoid_`.
- One or two sentences saying what the term is.
- This project's concepts only. General programming terms stay out.

## ADR

Home: where the repo's ADRs already live, or `docs/adr/NNNN-<slug>.md`, numbered one past the highest. Follow the shape of the ADRs already there, or this:

```markdown
# <Short title of the decision>

<One to three sentences: the context, what was decided, the alternative that lost, and why.>
```

The plan's line for that decision cites the ADR's path.
