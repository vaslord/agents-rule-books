# Assemble a project rule set

1. Match the brief to [catalog.json](catalog.json). Open only the relevant `domains/<domain>/catalog.json` files. Prefix each selected key with its domain, for example `dev/testing/e2e`.
2. Select the smallest set supported by the brief. Distinguish domain logic, service boundaries, and deployment responsibilities. Read a rule body only to resolve uncertainty. If nothing fits, skip assembly.
3. When recommending skills, consult only the relevant `domains/<domain>/SKILLS.md`. Keep recommendations separate from project files. Installation is a separate task.
4. Run `python3 assemble.py DESTINATION ID [ID ...]` from the library checkout or follow the [manual steps](README.md#manual-assembly). Preserve existing project instructions.
5. Verify the exact selection. The project index contains only task descriptions and local rule paths. Keep citations, review dates, bibliographies, and skill catalogs in this library.

Report the output path, chosen IDs, and a brief reason for each. State any assumptions.
