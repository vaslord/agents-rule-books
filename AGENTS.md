# Assemble a project rule set

For project setup from a brief, follow [setup-project](.agents/skills/setup-project/SKILL.md). The target is a separate project directory. Keep this repository as the library.

1. Read [catalog.json](catalog.json) and only the relevant domain catalogs. Select rules and skills independently. Use concrete responsibilities, stack, and risks from the brief.
2. Preview the exact selection. Apply it when asked for setup. For a recommendation or plan, stop after preview. Use [assemble.py](assemble.py) for rules-only exports to new directories.
3. Preserve project instructions and unrelated skills. Keep citations, review dates, and catalogs out of the generated index and rule files. Install selected skills only under the project's `.agents/skills/`.
4. Check the actual files. Report the project path, selection rationale, installed or reused skills, and remaining tool prerequisites.

When changing the library, keep the human skill lists and machine manifests in sync. Verify pinned sources and run `python3 -B -m unittest discover -s tests`.
