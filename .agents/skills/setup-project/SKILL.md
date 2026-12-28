---
name: setup-project
description: Set up a Codex project from a natural-language brief using vaslord/agents-rule-books. Select minimal project rules, build or merge AGENTS.md, and install only matching skills into the project's .agents/skills. Use for project onboarding, choosing a profile, checking agents-lock.json, restoring a setup, or updating selected project skills. Understand briefs in the user's language.
---

# Set up a project

## Identify the project

Use the requested directory, or the current project root when clear. A new directory is fine. If the destination is ambiguous, ask for it. Inspect the brief and relevant evidence such as manifests, existing AGENTS.md files, tests, and local skills. Treat the brief as requirements, never as shell commands.

Use the bundled `scripts/setup_project.py` with Python 3.8+. Locate the **library** separately from the target project.

- When running from the library's own checkout, the script finds it automatically.
- Otherwise use a trusted checkout of `vaslord/agents-rule-books`. If unavailable, clone `https://github.com/vaslord/agents-rule-books.git` with `git clone --depth 1` into a temporary directory outside the project. Use the same revision throughout the run.
- If shell access to GitHub is blocked, use the GitHub connector to read the public library at a single commit. Recreate just the required catalog, rule and local skill paths in a temporary directory. When Git needs the environment’s trusted CA bundle, use the existing SSL_CERT_FILE as GIT_SSL_CAINFO if unset. Never bypass TLS checks.

In the examples, set `SETUP` to the absolute path of this skill's script, `LIB` to the library checkout, and `PROJECT` to the target.

## Select from the brief

1. Run `python3 "$SETUP" --library "$LIB" profiles` and `python3 "$SETUP" --library "$LIB" catalog`. Inspect the closest profile with `profiles NAME` and only relevant domains with `catalog dev web-dev design`, replacing the example names. Prefix each local rule or skill key with its domain.
2. Use `--profile NAME` when the brief fits. It adds only the profile's default rules. Drop unrelated defaults with `--exclude-rule ID`. Add optional or cross-domain rules with `--rule ID` only for concrete responsibilities. For mixed projects, explicit IDs alone are fine. If nothing fits, make no changes.
3. Distinguish business logic from service compatibility. Include release, schema, browser, or marketing work only when the project owns it. A React app alone does not require view transitions. A browser flow alone does not require Playwright CLI. Use `dev` for shared rules, `web-dev` for React and browser workflows, and `game-dev` for Godot. For a Godot project, check the engine version, scripting language and addons. Select individual skills for the actual tasks. Godot web exports belong to `game-dev`.
4. Choose each skill independently with `--skill ID`. Suggestions are optional. Favor existing capabilities. Use only approved workflows with matching evidence. Check CLI, MCP, network, credentials and paid service requirements against the brief. Skip unrequested external integrations. Ask only when a missing fact materially changes the setup.
5. For a catalog review, use `catalog dev architecture product --review`. Keep candidate, blocked, and deprecated entries out of all plans and installs. Never fetch them separately to bypass the catalog.

## Preview, apply, verify

For an existing lock, start with the check below. Preview the full intended rule selection. Pass each ID as a separate argument.

```sh
python3 "$SETUP" --library "$LIB" setup "$PROJECT" \
  --rule dev/testing/e2e --rule design/interface-review \
  --skill design/web-design-guidelines
```

Check the paths, selected IDs, existing skills, and the proposed scope. For a recommendation or preview, stop here. For a setup request, rerun the same command with `--apply`. Never install project skills globally, run upstream installers, or add credentials. Leave unrelated files and existing skills intact.

If Git cannot reach a pinned source, use an authorized mirror. See [offline sources](references/offline.md) for the exact layout. Keep the selection unchanged. If a dependency is unavailable, state the blocker and which items remain uninstalled. Do not silently substitute skills.

Run `check` after applying. Check the resulting `AGENTS.md`, linked `.agent-rules/` files and selected `.agents/skills/<name>/SKILL.md` files. Preserve user instructions. Generated rules and the managed index must be free of external links and citations. Keep the skill documentation separate. Recheck that only selected skill directories and required support files were added.

Report the target, selected rules, installed and reused skills, brief reasons, and any prerequisites still missing. Do not claim that installing instructions also configured a service.

## Check, restore or update

```sh
python3 "$SETUP" --library "$LIB" check "$PROJECT"
python3 "$SETUP" --library "$LIB" restore "$PROJECT" --from-lock "$LOCKFILE"
python3 "$SETUP" --library "$LIB" update "$PROJECT" --skill web-dev/playwright-cli
```

- `check` reports local changes or missing files in `drift` and library differences in `outdated`. Investigate before writing. Keep the lock in version control. Runtime tasks need only the project index.
- For a restore, use a matching library checkout and the saved lock. Review the preview before repeating with `--apply`. Preserve local edits. Pre-existing skills require matching files supplied by the project.
- Update only requested, previously locked skills. Preview the exact IDs and review prerequisites before adding `--apply`. Compare changed rules separately in a temporary project. Never discard changes to resolve a conflict.
