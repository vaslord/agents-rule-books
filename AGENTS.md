# Assemble a project rule set

For project setup from a brief, follow [setup-project](.agents/skills/setup-project/SKILL.md). The target is a separate project directory. Keep this repository as the library.

1. Check [profiles](profiles/index.json), [domains](catalog.json) and only the relevant domain catalogs. Select rules and skills independently. Match responsibilities, stack and risks. Select only approved skills. Never install profile suggestions by default.
2. Preview the exact selection. Apply it when asked for setup. For a recommendation or plan, stop after preview. Use [assemble.py](assemble.py) for rules-only exports to new directories.
3. Preserve project instructions and unrelated skills. Keep citations, review dates, and catalogs out of the generated index and rule files. Install selected skills only under the project's `.agents/skills/`.
4. Check the actual files and verify `agents-lock.json` with `check`. Report the project path, selection rationale, installed or reused skills, and remaining tool prerequisites.

When changing the library, keep the human skill lists and machine manifests in sync. Check pinned sources, review metadata and profile references. Recheck [selection](README.md#evaluate-project-selection) when changing recommendations. Run `python3 -B -m unittest discover -s tests`.
