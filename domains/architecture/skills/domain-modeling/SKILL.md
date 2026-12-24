---
name: domain-modeling
description: Resolve conflicting business terms, ownership and state transitions with concrete examples. Use when a domain distinction changes behavior, a contract, or the meaning of an event across contexts. Skip routine glossary edits, standalone ADRs and technical refactors.
---

# Domain modeling

## Find the ambiguity

- Start with the user's example. Identify the actor, action, affected entity and observable outcome.
- Read only the relevant project terms, decisions, contracts, tests and implementation. Follow existing names, languages and document locations. Use the project's context map when available.
- Separate current behavior from intended behavior. If evidence disagrees, show the smallest example where the outcomes differ. Ask one focused question when the answer would change a contract or a business rule.

## Test the distinction

- Use an ordinary case and a boundary case. Try a partial operation, a repeated event or an invalid transition when relevant. State the initial conditions, action, expected result and what must remain unchanged.
- Identify who owns each state change. If a term has different meanings in two contexts, explain what crosses the boundary and how each side interprets it.
- Derive expectations from agreed behavior. For a rule within a module, suggest a test through its public interface. For independently released services, identify the consumer expectation and the provider response or event that would verify it.

## Record only what is settled

- For analysis or proposals, return the examples, open questions and suggested wording without editing files.
- When documentation changes are requested, use the [glossary guide](references/glossary.md) for agreed terms. Use the [decision guide](references/decisions.md) for a significant trade-off. Preserve earlier decisions and link replacements.
- Keep proposals distinct from accepted decisions. Avoid renaming code, changing public contracts or creating extra documents outside the requested scope.
- Check examples against the agreed terms and verify any new links. Report remaining discrepancies and affected contracts.
