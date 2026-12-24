"""Score independent setup-project previews against the project briefs."""

import argparse
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT / ".agents/skills/setup-project/scripts"))
from policy import selection
from rules import prepare


def cases():
    return {p.stem: json.loads(p.read_text(encoding="utf-8"))
            for p in sorted((ROOT / "evals/project-selection").glob("*.json"))}


def evaluate(case, plan):
    errors = []
    if not isinstance(plan, dict) or plan.get("applied") is not False:
        return ["expected a setup preview"]
    if plan.get("profile") != case["profile"]:
        errors.append(f"expected profile {case['profile']}")
    for group in ("rules", "skills"):
        items = plan.get("selected_" + group)
        if not isinstance(items, list) or not all(isinstance(s, str) for s in items):
            errors.append(f"invalid selected_{group}")
            continue
        missing = set(case["expected_" + group]) - set(items)
        forbidden = set(case["forbidden_" + group]) & set(items)
        if missing:
            errors.append(f"missing {group} {sorted(missing)}")
        if forbidden:
            errors.append(f"forbidden {group} {sorted(forbidden)}")
        if group == "skills" and len(items) > case["max_skills"]:
            errors.append(f"too many skills (limit {case['max_skills']})")
        try:
            if group == "rules":
                prepare(items, ROOT)
            else:
                selection(ROOT, items)
        except (ValueError, KeyError, OSError) as exc:
            errors.append(str(exc))
    return errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reports", nargs="?", type=Path)
    parser.add_argument("--briefs", action="store_true", help="print blind inputs only")
    args = parser.parse_args()
    suite = cases()
    if args.briefs:
        print(json.dumps({key: case["brief"] for key, case in suite.items()}, indent=2))
        return
    if not args.reports:
        parser.error("supply the directory of preview JSON files or --briefs")
    passed = 0
    for key, case in suite.items():
        try:
            plan = json.loads((args.reports / f"{key}.json").read_text(encoding="utf-8"))
            errors = evaluate(case, plan)
        except (ValueError, OSError) as exc:
            errors = [str(exc)]
        print(key, " | ".join(errors) if errors else "PASS")
        passed += not errors
    print(f"{passed}/{len(suite)} passed")
    if passed != len(suite) or not suite:
        sys.exit(1)


if __name__ == "__main__":
    main()
