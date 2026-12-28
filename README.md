# Agent Rule Books

Give Codex a project brief. The [setup-project skill](.agents/skills/setup-project/SKILL.md) selects the rules and skills needed for that project. At runtime, the generated `AGENTS.md` directs agents to short, task-specific instructions.

## Set up a project with Codex

Open this checkout in Codex and specify a separate target project. The setup skill lives in the repository's [local skills directory](.agents/skills/setup-project/). If the skill is already available in your Codex session, invoke it from the target project instead.

> $setup-project Configure ../storefront for a React checkout team. We use Playwright CLI for browser journeys, review form accessibility, and optimize unnecessary renders. Another team owns the API and releases.

For a read-only recommendation, add “Plan only.” Codex interprets the description and selects IDs. The Python helper previews the plan, checks paths and writes only the selected items. You can also run the same steps from this checkout.

```sh
setup=.agents/skills/setup-project/scripts/setup_project.py
python3 "$setup" profiles
python3 "$setup" catalog dev web-dev design
python3 "$setup" setup ../storefront \
  --rule dev/testing/e2e --rule design/interface-review \
  --skill web-dev/playwright-cli --skill web-dev/vercel-react-best-practices \
  --skill design/web-design-guidelines
```

Append `--apply` to the last command to write files. Omit all `--skill` arguments for rules only. A standalone copy of the skill accepts `--library /path/to/agents-rule-books` before the subcommand.

- **Project instructions** live in a marked section of `AGENTS.md`. A later selection replaces the generated section. Custom instructions outside it stay intact.
- **Rules** live in `.agent-rules/`. The project index and rendered rules exclude external citations and review dates.
- **Skills** live in `.agents/skills/<name>/`. Their own upstream documentation and necessary resources stay together. The helper reuses existing local skills and leaves unrelated files intact. It never removes old skills or installs system tools.
- **Dependencies** appear in the preview. Installing a skill does not configure browsers, service accounts, credentials, or MCP servers.

Use Python 3.8+ and a recent Git with sparse checkout for remote Git sources. The helper fetches pinned skill directories or a checksum-verified release, validates them in temporary storage, and then writes to the project. It runs no upstream installer. For restricted environments see [offline sources](.agents/skills/setup-project/references/offline.md).

## Project profiles

Choose the closest [profile](profiles/index.json) for the brief. Start from its defaults, exclude irrelevant rules, then add specific risks. Only explicit `--skill` IDs can install a skill.

| Profile | Default rules |
| --- | --- |
| [landing](profiles/landing.json) | Marketing page copy |
| [saas](profiles/saas.json) | Acceptance criteria |
| [backend-api](profiles/backend-api.json) | Test strategy |
| [microservices](profiles/microservices.json) | Module boundaries and service contracts |
| [godot](profiles/godot.json) | Verify changes before handoff |
| [mobile](profiles/mobile.json) | Acceptance criteria |
| [cli](profiles/cli.json) | Test strategy |
| [library](profiles/library.json) | Test strategy |
| [documentation](profiles/documentation.json) | User guides |
| [research](profiles/research.json) | Choose a specific rule or skill from the brief |

```sh
python3 "$setup" profiles microservices
python3 "$setup" setup ../orders --profile microservices \
  --exclude-rule architecture/boundaries --rule dev/delivery/rollout
```

This preview covers service compatibility and safe rollout. A profile never installs suggested skills. Include the full desired rule list when replacing an existing selection. A skills-only run keeps the current rules.

### Game and web development

Use [game-dev](domains/game-dev/SKILLS.md) for Godot and [web-dev](domains/web-dev/SKILLS.md) for React, Next.js and Playwright CLI. Shared testing and delivery rules keep their `dev/` IDs.

For example, preview a scene refactor in a Godot 4 project with GDScript.

```sh
python3 "$setup" catalog game-dev
python3 "$setup" setup ../platformer --profile godot \
  --rule game-dev/godot-scenes \
  --skill game-dev/scene-organization --skill game-dev/gdscript-patterns
```

All 60 GodotPrompter skills are optional. The example selects two. Add `--skill game-dev/godot-testing` for GUT or gdUnit4. The installer skips plugin hooks, subagents and global settings. Use `game-dev/web-export` to ship a Godot game to the browser.

Older commands and locks using `dev/playwright-cli`, `dev/vercel-react-best-practices` or `dev/vercel-react-view-transitions` still work with this installer. Existing locks retain their IDs. New selections use `web-dev/`. Refresh standalone copies of `setup-project` before using the new catalogs.

### When to select domain modeling

The SaaS, backend API and microservices profiles suggest [domain modeling](domains/architecture/skills/domain-modeling/SKILL.md) when a term changes a contract or business outcome. For example, ordering and billing may disagree on whether a cancellation guarantees a refund.

```sh
python3 "$setup" setup ../orders --profile microservices \
  --rule architecture/glossary --skill architecture/domain-modeling
```

Routine glossary or ADR edits only need the matching rule. The approved workflow is maintained in this library. Its [manifest](domains/architecture/skills.json) records the upstream revision for review. The installer uses the local files and locks their content.

## Check, update and reproduce a setup

Commit the generated `agents-lock.json` with the project. It records the profile, selected rule hashes, managed index hash, skill sources, revisions and content checksums. A Git checkout also records the library revision. The lock is used during setup and maintenance. Agents doing project work can skip it.

```sh
python3 "$setup" check ../storefront
python3 "$setup" update ../storefront --skill web-dev/playwright-cli
python3 "$setup" restore ../storefront-copy --from-lock ../storefront/agents-lock.json
```

- **Check** exits nonzero for local changes or missing files (`drift`) and differences from the library (`outdated`). Instructions outside the managed section are ignored.
- **Update** previews changes to the named locked skills using approved pins in the supplied library. Other skills and rules stay in place. Compare rule updates separately in a fresh directory.
- **Restore** needs a trusted checkout matching the locked rules and pins. Start with `library_revision` when available. Supply an older lock and matching checkout to roll back clean managed files. The helper verifies staged content before writing. Skills reused from the project are marked `pre-existing` and require matching local files.
- Review paths, dependencies and replacements before repeating an update or restore with `--apply`. Resolve local edits first. Unselected files remain in place. Previously managed skills remain tracked during setup.

## Domains

| Domain | Rules | Optional skills |
| --- | --- | --- |
| [Architecture](domains/architecture/catalog.json) | [Boundaries, domain vocabulary, decisions](domains/architecture/rules) | [Domain modeling](domains/architecture/SKILLS.md) |
| [Product](domains/product/catalog.json) | [User needs, acceptance criteria, prototyping](domains/product/rules) | [Prototype candidate](domains/product/SKILLS.md) |
| [Development](domains/dev/catalog.json) | [Testing](domains/dev/rules/testing), [delivery](domains/dev/rules/delivery), [verification](domains/dev/rules/workflow/verification.md) | [Shared development candidates](domains/dev/SKILLS.md) |
| [Web development](domains/web-dev/catalog.json) | [React component state](domains/web-dev/rules/react-state.md) | [React and Playwright CLI](domains/web-dev/SKILLS.md) |
| [Game development](domains/game-dev/catalog.json) | [Godot scene boundaries](domains/game-dev/rules/godot-scenes.md) | [GodotPrompter](domains/game-dev/SKILLS.md) |
| [Design](domains/design/catalog.json) | [Interface review](domains/design/rules/interface-review.md) | [UI UX Pro Max, Taste Skill, Web Design Guidelines](domains/design/SKILLS.md) |
| [Copywriting](domains/copywriting/catalog.json) | [Marketing pages](domains/copywriting/rules/page-copy.md) | [Positioning, writing, editing, and interface copy](domains/copywriting/SKILLS.md) |
| [Documentation](domains/docs/catalog.json) | [User guides](domains/docs/rules/user-guides.md) | [Metabase writing and review skills](domains/docs/SKILLS.md) |
| [Research](domains/research/catalog.json) | [Website references](domains/research/rules/design-references.md) | [Find design references and Firecrawl](domains/research/SKILLS.md) |

A **rule** is a short instruction for a recurring task. A **skill** is an optional workflow or tool integration. Each domain has a readable `SKILLS.md` and an installable `skills.json` manifest. The documentation snapshots in the list are historical references. Use `docs/metabase-docs` for current work.

### Review and approval

`python3 "$setup" catalog dev architecture product --review` shows review metadata, including two [Matt Pocock](https://github.com/mattpocock/skills) candidates. [Diagnosing bugs](domains/dev/candidates.json) and [prototype](domains/product/candidates.json) are review-only. They live outside installation manifests so older installers also skip them.

- `candidate` records a proposed workflow. Keep it in the domain's `candidates.json`. Check the author, pinned files, behavior, tools and service costs before seeking approval.
- `approved` allows selection for a matching task. After explicit approval, move the entry into `skills.json`, update its status and review date, and refresh `SKILLS.md`.
- `deprecated` and `blocked` entries are excluded from normal discovery and installation. Missing and unknown statuses also prevent installation.
- Each entry records `author`, `origin`, `reviewed_at`, `verified_in_project`, and runtime dependencies for CLI, MCP, credentials, network and paid services. Mark project verification only after confirmed use. Review dates indicate a catalog check. CLI detection is advisory.

### Skill sources and prerequisites

The manifests list review dates for all 75 approved workflows. None requires an external MCP server. Some still use online services. A citation in a rule does not add a skill to the installation catalog.

| Origin | Installable skills | Runtime requirements |
| --- | --- | --- |
| [Vercel](domains/web-dev/SKILLS.md) | `vercel-react-best-practices`, `vercel-react-view-transitions`, `web-design-guidelines` | React features depend on framework support. UI review uses bundled guidance. |
| [Jan Mesarč](domains/game-dev/SKILLS.md) | GodotPrompter v1.19.0, 60 skills | Godot 4. Check the selected language, test framework, addons and export target. |
| [Microsoft](domains/web-dev/SKILLS.md) | `playwright-cli` | Browser and Playwright CLI or a compatible local Playwright installation. |
| [UI UX Pro Max](domains/design/SKILLS.md) | `ui-ux-pro-max` | Python 3 for local search. |
| [Taste Skill](domains/design/SKILLS.md) | `design-taste-frontend`, `taste-copywriting` | Node.js for the design tools. The writing guide works independently. |
| [Marketing Skills](domains/copywriting/SKILLS.md) | `product-marketing`, `copywriting`, `copy-editing` | Product and audience context. |
| [Metabase](domains/docs/SKILLS.md) | `metabase-docs` | Current replacement for the two historical skills. Shared style files are included. |
| [Firecrawl](domains/research/SKILLS.md) | `firecrawl-search`, `firecrawl-scrape` | Firecrawl CLI and service access. Requests can consume credits. |
| [Local adaptation of Matt Pocock's workflow](domains/architecture/SKILLS.md) | `domain-modeling` | Local project files only. Preserves prior decisions and existing documentation conventions. |
| [Local workflow](domains/research/skills/find-design-references/SKILL.md) | `find-design-references` | Browser and search are sufficient. Firecrawl and Mobbin are optional. |

## Export rules only

Give the agent access to this repository and a prompt like this one.

> Follow the [assembly instructions](AGENTS.md) in `vaslord/agents-rule-books`. Prepare a minimal rules-only set in `../storefront` for our checkout team. We design the form, write landing page copy, and test the purchase journey in a browser. Another team owns the backend and releases. Explain the selection and recommend relevant skills separately.

The agent reads the [domain index](catalog.json), then only the matching domain catalogs. Each rule ID combines the domain with a key from its catalog. For example, `dev` and `testing/e2e` give `dev/testing/e2e`.

One possible selection for the brief above uses the [assembler](assemble.py) from a library checkout with Python 3.8+ and no external dependencies.

```sh
python3 assemble.py ../storefront \
  dev/testing/e2e design/interface-review copywriting/page-copy
```

The rules-only assembler validates the selection before creating a new directory. It deduplicates IDs and refuses to overwrite an existing destination. Legacy IDs such as `testing/e2e` still resolve to their development rules.

### Rules-only output

The example produces `agents-lock.json`, three files under `.agent-rules/` and this `AGENTS.md`.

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

## Evaluate project selection

Use [twelve project briefs](evals/project-selection) to test the agent's choices independently of the installer tests.

1. Run `python3 evals/score.py --briefs`. Give the agent only the brief text, the library and an empty target per case.
2. Ask for a preview and save its raw JSON under the case ID, for example `../reports/p1.json`. Keep reports outside the library.
3. Run `python3 evals/score.py ../reports`. Missing reports, wrong profiles, missing or forbidden IDs, unapproved skills, excess skills and applied plans fail the run.

## Maintaining the library

- Register each domain in [catalog.json](catalog.json). Give it a local `catalog.json`, a `rules/` directory, a `SKILLS.md` list, and a `skills.json` manifest. Pin the source revision, check its declared skill name and support files, and record runtime prerequisites. See [the web development manifest](domains/web-dev/skills.json).
- Keep one task per rule. Use a stable key, a plain task description, and a source for every directive. Follow the [E2E example](domains/dev/rules/testing/e2e.md) for citation syntax. Update the review date after checking the sources.
- Run `python3 -B -m unittest discover -s tests` to check catalog coverage, references, and project output offline. Recheck external links separately.
- Check profile defaults, optional rules and suggestions against real tasks. Re-run the project selection evaluation after changing selection guidance.

The original development rules draw on [Vercel's testing guidance](https://github.com/vercel/next.js/blob/canary/AGENTS.md#writing-tests) and [Evgeny Matsyuk's article](https://habr.com/ru/articles/1124186/) on testing and safe releases.
