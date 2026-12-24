# Assemble a project rule set

When given a project description, read [catalog.json](catalog.json) first.
Select the smallest set of IDs justified by the project's workflows and risks.
Open a rule only to resolve uncertainty. If no rules fit, explain why and skip assembly.

- Distinguish business rules inside a module from contracts between independently deployed services.
- Include database, feature flag, and rollout guidance only for projects that need it.
- Ask about a missing detail only if it materially changes the selection. State assumptions.

Run `python3 assemble.py DESTINATION ID [ID ...]` with the selected IDs.
For a manual build, follow the [README](README.md#manual-assembly).
Copy only the selected rules. Preserve their source links and review dates.
Never copy this library's AGENTS.md into the project.

Verify that the generated index and copied files match the selection exactly.
Report the output path, selected IDs, and a short reason for each.
