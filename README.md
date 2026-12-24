# Agent Rule Books

Pick rules for a project from its brief. Each agent then reads just the local files relevant to its current task. The library keeps the citations, review dates, and optional skills.

## Domains

| Domain | Rules | Optional skills |
| --- | --- | --- |
| [Development](domains/dev/catalog.json) | [Testing](domains/dev/rules/testing), [delivery](domains/dev/rules/delivery), [verification](domains/dev/rules/workflow/verification.md) | [React, Playwright, PactFlow, LaunchDarkly](domains/dev/SKILLS.md) |
| [Design](domains/design/catalog.json) | [Interface review](domains/design/rules/interface-review.md) | [UI UX Pro Max, Taste Skill, Web Design Guidelines](domains/design/SKILLS.md) |
| [Copywriting](domains/copywriting/catalog.json) | [Marketing pages](domains/copywriting/rules/page-copy.md) | [Positioning, writing, editing, and interface copy](domains/copywriting/SKILLS.md) |
| [Documentation](domains/docs/catalog.json) | [User guides](domains/docs/rules/user-guides.md) | [Metabase writing and review skills](domains/docs/SKILLS.md) |
| [Research](domains/research/catalog.json) | [Website references](domains/research/rules/design-references.md) | [Find design references and Firecrawl](domains/research/SKILLS.md) |

A **rule** is a short instruction for a recurring task. A **skill** is an optional workflow or tool integration. Skill lists link to upstream projects or local workflows. Assembly never installs skills.

## Start with a brief

Give the agent access to this repository and a prompt like this one.

> Follow the [assembly instructions](AGENTS.md) in `vaslord/agents-rule-books`. Prepare a minimal set in `../storefront` for our checkout team. We design the form, write landing page copy, and test the purchase journey in a browser. Another team owns the backend and releases. Explain the selection and recommend relevant skills separately.

The agent reads the [domain index](catalog.json), then only the matching domain catalogs. Each rule ID combines the domain with a key from its catalog. For example, `dev` and `testing/e2e` give `dev/testing/e2e`.

One possible selection for the brief above uses the [assembler](assemble.py) from a library checkout with Python 3.8+ and no external dependencies.

```sh
python3 assemble.py ../storefront \
  dev/testing/e2e design/interface-review copywriting/page-copy
```

The assembler validates the selection before creating a new directory. It deduplicates IDs and refuses to overwrite an existing destination. Legacy IDs such as `testing/e2e` still resolve to their development rules.

## What the project receives

The example produces three files under `.agent-rules/` and this `AGENTS.md`.

```md
# Project rules

Before starting, read only the files that match your current task.
Recheck this list when the task changes. If nothing matches, load nothing.

- [Changing or testing a critical user journey through a UI or public API](.agent-rules/dev/testing/e2e.md)
- [Designing or reviewing controls, forms, keyboard navigation, and motion](.agent-rules/design/interface-review.md)
- [Writing or revising marketing pages, claims, and calls to action](.agent-rules/copywriting/page-copy.md)
```

The project index contains only routing instructions and local links. The rule files contain the instructions and examples. Both exclude source links, citations, review dates, and skill lists. The project works offline.

[Codex loads project instructions at startup](https://developers.openai.com/codex/guides/agents-md/). Other agents can read the project's `AGENTS.md` explicitly. This guides the agent’s reading order. File permissions remain unchanged.

## Manual assembly

1. Choose domains and rule IDs. Open only the selected files in `domains/<domain>/rules/`.
2. Save the title, directives, and examples to `.agent-rules/<domain>/<key>.md`. Remove trailing citation labels and everything from `Sources reviewed` onward.
3. Build the short index above using the selected task descriptions and relative paths. For existing projects, merge the relevant entries into the existing instructions.
4. Check that the selected IDs and local files match exactly. Keep the library's own `AGENTS.md`, catalogs, and skills out of the project.

## Maintaining the library

- Register each domain in [catalog.json](catalog.json). Give it a local `catalog.json`, a `rules/` directory, and a `SKILLS.md` list with verified links and use cases.
- Keep one task per rule. Use a stable key, a plain task description, and a source for every directive. Follow the [E2E example](domains/dev/rules/testing/e2e.md) for citation syntax. Update the review date after checking the sources.
- Run `python3 -B -m unittest discover -s tests` to check catalog coverage, references, and project output offline. Recheck external links separately.
- To refresh a project, build its IDs into a new directory and review the diff before merging changes.

The original development rules draw on [Vercel's testing guidance](https://github.com/vercel/next.js/blob/canary/AGENTS.md#writing-tests) and [Evgeny Matsyuk's article](https://habr.com/ru/articles/1124186/) on testing and safe releases.
