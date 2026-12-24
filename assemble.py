"""Build a rules-only project with the same renderer as the setup-project skill."""

import argparse
import sys
from pathlib import Path

LIBRARY = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(LIBRARY / ".agents/skills/setup-project/scripts"))
from rules import prepare as render_rules
import project_lock as locks


def prepare(ids):
    return render_rules(ids, LIBRARY)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path, help="new directory to create")
    parser.add_argument("ids", nargs="+", help="domain/rule IDs, e.g. dev/testing/e2e")
    args = parser.parse_args()
    try:
        files = prepare(args.ids)
        lock = locks.snapshot(files, files["AGENTS.md"].encode(), library=LIBRARY)
        files[locks.LOCK] = locks.encode(lock).decode()
        args.destination.mkdir(parents=True)
    except FileExistsError:
        parser.error("destination exists. Choose a new directory to preserve existing files")
    except (ValueError, OSError) as exc:
        parser.error(str(exc))

    for relative, content in files.items():
        path = args.destination / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content.encode("utf-8"))
    print(f"Created {args.destination} with {len(lock['rules'])} rules")


if __name__ == "__main__":
    main()
