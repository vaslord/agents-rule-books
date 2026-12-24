# Agent Rule Books

A library of short, stack-independent instructions for coding agents. Choose rules once for a project, then read only the ones relevant to each task.

- **At project setup**, an agent matches a project description to the [catalog](catalog.json). Each entry contains an ID and a task description. The agent chooses the IDs.
- **During development**, the project's `AGENTS.md` lists just those tasks and links to local Markdown files. A release agent can open rollout guidance without loading test-writing rules.

## Start with a project description

Give an agent access to this repository and a prompt like this one. Replace the brief and output path with your own.

> Follow the [assembly instructions](AGENTS.md) in `vaslord/agents-rule-books`. Create a minimal rule set in `../storefront` for a web storefront. Our team owns the checkout UI and its E2E tests. We release behind flags, starting with a small group. Another team owns the backend, service contracts, and database. Explain each selection and verify the resulting files.

One suitable selection is shown below. The optional [assembler](assemble.py) uses Python 3.8+ and the standard library. Run it from the library checkout.

```sh
python3 assemble.py ../storefront \
  testing/strategy testing/expectations testing/e2e \
  delivery/feature-flags delivery/rollout workflow/verification
```

The command creates a new directory containing a short `AGENTS.md` and six files under `.agent-rules/`. It rejects unknown IDs and existing destinations. The project needs no Python installation or connection to this repository.

| Current task | Files to open in this project |
| --- | --- |
| Fix a checkout test that waits a fixed number of seconds | `testing/e2e` |
| Decide whether to keep a unit test | `testing/strategy` |
| Plan the release stages and rollback thresholds | `delivery/rollout` |
| Report validation results | `workflow/verification` |
| Correct a typo in documentation | None |

The index guides file selection. [Codex reads project instructions at startup](https://developers.openai.com/codex/guides/agents-md/). Other agents can read the project's `AGENTS.md` explicitly. The links do not enforce access restrictions.

## Rule catalog

| ID | Use for |
| --- | --- |
| [testing/strategy](rules/testing/strategy.md) | Choosing between integration and focused unit tests |
| [testing/expectations](rules/testing/expectations.md) | Deriving assertions from requirements |
| [testing/e2e](rules/testing/e2e.md) | Critical UI or API journeys, isolation, and reliable waits |
| [testing/domain-contracts](rules/testing/domain-contracts.md) | Business rules at a module's public boundary |
| [testing/transactions](rules/testing/transactions.md) | Behavior that depends on real database transactions |
| [testing/service-contracts](rules/testing/service-contracts.md) | Consumer expectations, provider verification, and deployment compatibility |
| [delivery/feature-flags](rules/delivery/feature-flags.md) | Testing both flag states and switching a feature off |
| [delivery/migrations](rules/delivery/migrations.md) | Schema changes compatible with older application versions |
| [delivery/rollout](rules/delivery/rollout.md) | Staged exposure, metrics, and rollback decisions |
| [workflow/verification](rules/workflow/verification.md) | Running checks and reporting gaps |

For example, a pricing library can use `testing/domain-contracts` for discount calculations. Add `testing/service-contracts` when independently deployed consumers rely on a service interface. Each file stands on its own.

## Manual assembly

1. Select the applicable keys in [catalog.json](catalog.json). Copy each `rules/<id>.md` to `.agent-rules/<id>.md` in the project, preserving subdirectories.
2. Create a project `AGENTS.md` or merge the section below into existing instructions. Include one link per selected ID using the catalog description. Keep the library's own [AGENTS.md](AGENTS.md) here.
3. Check that every link resolves, every selected ID appears once, and no unrelated files were copied.

```md
# Project rules

Before starting, read only the files that match your current task.
Recheck this list when the task changes. If nothing matches, load nothing.
Follow source links only when reviewing the rules themselves.

- [Changing or testing a critical user journey through a UI or public API](.agent-rules/testing/e2e.md)
```

## Sources and maintenance

The starting point is [Vercel's test-writing guidance](https://github.com/vercel/next.js/blob/canary/AGENTS.md#writing-tests), alongside [Evgeny Matsyuk's article](https://habr.com/ru/articles/1124186/) on E2E tests, domain contracts, and safe releases. The rules adapt these and other sources to work across stacks.

- Keep one task per file. Use a stable `area/name` ID, add its trigger to `catalog.json`, and link it in the table above.
- Link every directive to the supporting section of a primary source. Use `Sources reviewed YYYY-MM-DD.` to record the last time you compared the guidance with its sources.
- Run `python3 -B -m unittest discover -s tests` to check the catalog, source references, and assembly behavior offline. Review external links and their content separately.
- Project copies are snapshots. To refresh one, assemble its IDs in a new directory and review the diff before merging local changes.
