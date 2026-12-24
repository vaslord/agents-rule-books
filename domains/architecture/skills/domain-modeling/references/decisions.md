# Architecture decision records

Capture a decision when the team faces a consequential trade-off and a future maintainer would need the rationale. A new term alone belongs in the glossary.

Use the project's existing ADR location, numbering, format and status vocabulary. If none exists, use the next available number in `docs/adr/NNNN-short-title.md`.

- State the context, status, decision, alternatives and consequences. Include the main cost as well as the benefit.
- Keep proposed decisions separate. A proposal leaves the current decision in force.
- When an accepted decision replaces another, give the replacement a new record and link to the original. Mark the original as superseded and link back to its successor. Preserve its rationale and history. Never delete or overwrite a prior ADR to make room for a replacement.
- If records are immutable, keep the original untouched and record the relationship in the decision index. Check that the successor and predecessor can both be found.
