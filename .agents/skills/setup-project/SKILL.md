---
name: setup-project
description: Set up a Codex project from a natural-language brief using vaslord/agents-rule-books. Select minimal project rules, build or merge AGENTS.md, and install only matching skills into the project's .agents/skills. Use for project onboarding, repository configuration, or requests to pick a rule set and local skills. Understand briefs in the user's language.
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

1. Run `python3 "$SETUP" --library "$LIB" catalog` and choose the applicable domains.
2. Run `python3 "$SETUP" --library "$LIB" catalog dev design`, replacing the example domains. This reads their task descriptions. Prefix local keys with the domain. Use the returned IDs only.
3. Choose each rule for a concrete task or risk. Choose a skill only when its workflow will actually be used. Rules and skills are independent. If nothing fits, make no changes.
4. Distinguish business logic from service compatibility. Include release, schema, browser, or marketing work only when the project owns it. Skip stack-specific skills without matching evidence. Check tool prerequisites. A React app alone does not require view transitions. A browser flow alone does not require Playwright CLI. Choose one suitable design workflow unless distinct tasks require more.
5. Favor existing local capabilities. Avoid duplicate skills, whole collections, and optional extras. Ask a focused question only if the answer would materially change the setup.

## Preview, apply, verify

Preview the exact selection. Pass each ID as a separate argument.

```sh
python3 "$SETUP" --library "$LIB" setup "$PROJECT" \
  --rule dev/testing/e2e --rule design/interface-review \
  --skill design/web-design-guidelines
```

Check the paths, selected IDs, existing skills, and the proposed scope. For a recommendation or preview, stop here. For a setup request, rerun the same command with `--apply`. Never install project skills globally, run upstream installers, or add credentials. Leave unrelated files and existing skills intact.

If Git cannot reach a pinned source, use an authorized mirror. See [offline sources](references/offline.md) for the exact layout. Keep the selection unchanged. If a dependency is unavailable, state the blocker and which items remain uninstalled. Do not silently substitute skills.

Check the resulting `AGENTS.md`, linked `.agent-rules/` files and selected `.agents/skills/<name>/SKILL.md` files. Preserve user instructions. Generated rules and the managed index must be free of external links and citations. Keep the skill documentation separate. Recheck that only selected skill directories and required support files were added.

Report the target, selected rules, installed and reused skills, brief reasons, and any prerequisites still missing. Do not claim that installing instructions also configured a service.
