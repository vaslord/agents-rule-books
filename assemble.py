"""Copy an agent's explicit rule selection into a new project directory."""

import argparse
import json
import re
from pathlib import Path

LIBRARY = Path(__file__).resolve().parent
HEADER = """# Project rules

Before starting, read only the files that match your current task.
Recheck this list when the task changes. If nothing matches, load nothing.
Follow source links only when reviewing the rules themselves.

"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path, help="new directory to create")
    parser.add_argument("ids", nargs="+", help="rule IDs from catalog.json")
    args = parser.parse_args()
    catalog = json.loads((LIBRARY / "catalog.json").read_text(encoding="utf-8"))

    files = {}
    links = []
    for rule in dict.fromkeys(args.ids):
        if rule not in catalog or not re.fullmatch(r"[a-z0-9-]+/[a-z0-9-]+", rule):
            parser.error(f"unknown rule ID {rule!r}. See catalog.json")
        source = LIBRARY / "rules" / f"{rule}.md"
        if not source.is_file():
            parser.error(f"missing rule file {source}")
        relative = f".agent-rules/{rule}.md"
        files[relative] = source.read_bytes()
        links.append(f"- [{catalog[rule]}]({relative})")

    try:
        args.destination.mkdir(parents=True)
    except FileExistsError:
        parser.error("destination exists. Choose a new directory to preserve existing files")

    for relative, content in files.items():
        path = args.destination / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content)
    index = HEADER + "\n".join(links) + "\n"
    (args.destination / "AGENTS.md").write_text(index, encoding="utf-8")
    print(f"Created {args.destination} with {len(files)} rules")


if __name__ == "__main__":
    main()
