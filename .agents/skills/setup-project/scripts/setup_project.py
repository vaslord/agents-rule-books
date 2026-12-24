"""List task triggers, preview a selection, or apply it to a single Codex project."""

import argparse
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

sys.dont_write_bytecode = True
from rules import HEADER, catalog, prepare
from sources import SLUG, check_skill, stage, validate

SKILLS = Path(".agents/skills")
BEGIN = "<!-- setup-project:start -->"
END = "<!-- setup-project:end -->"


def load_domain(library, domain):
    if not SLUG.fullmatch(domain) or domain not in catalog(library):
        raise ValueError(f"unknown domain {domain!r}")
    folder = library / "domains" / domain
    return json.loads((folder / "skills.json").read_text(encoding="utf-8"))


def describe(library, domains):
    if not domains:
        return catalog(library)
    result = {}
    for domain in domains:
        entries = load_domain(library, domain)
        result[domain] = {
            "rules": catalog(library / "domains" / domain),
            "skills": {key: entry["when"] for key, entry in entries.items()},
        }
    return result


def selection(library, ids):
    skills = {}
    for key in ids:
        domain, _, name = key.partition("/")
        spec = load_domain(library, domain).get(name)
        if not SLUG.fullmatch(name) or not spec:
            raise ValueError(f"unknown skill ID {key!r}")
        validate(spec)
        if name in skills and spec != skills[name]:
            raise ValueError(f"conflicting skill name {name}")
        skills[name] = spec
    return skills


def safe(root, rel):
    path = root
    for part in Path(rel).parts:
        path = path / part
        if path.is_symlink():
            raise ValueError(f"refusing to write through link {path}")
    return path


SKILL_INDEX = "# Project skills\n\nUse only project skills relevant to the current task.\n"


def is_generated(text):
    if text == SKILL_INDEX.strip():
        return True
    if not text.startswith(HEADER):
        return False
    return all(re.fullmatch(r"- \[[^\]\n]+\]\(\.agent-rules/[a-z0-9/-]+\.md\)", line)
               for line in text[len(HEADER):].splitlines())


def merge(existing, index):
    if not index and existing:
        return existing
    if not index:
        index = SKILL_INDEX
    if existing == index:
        return existing
    if BEGIN in existing or END in existing:
        if existing.count(BEGIN) != 1 or existing.count(END) != 1 or existing.index(END) < existing.index(BEGIN):
            raise ValueError("ambiguous setup-project block in AGENTS.md")
        before, _, rest = existing.partition(BEGIN)
        managed, _, after = rest.partition(END)
        old = managed.strip()
        if old != index.strip() and not is_generated(old):
            raise ValueError("existing managed section contains custom edits")
    elif is_generated(existing.strip()):
        before, after = "", "\n"
    else:
        if HEADER in existing:
            raise ValueError("legacy index has custom edits. Merge manually to avoid duplicate rules")
        before = existing + (("\n" if existing.endswith("\n") else "\n\n") if existing else "")
        after = "\n"
    return before + BEGIN + "\n" + index.rstrip() + "\n" + END + after


def unchanged(target, payload):
    if not target.exists():
        return False
    if not target.is_file() or target.read_bytes() != payload:
        raise ValueError(f"existing file differs, leaving project unchanged: {target}")
    return True


def write_project(project, changes, index, original):
    """Write new files exclusively and replace the managed index last."""
    created, dirs = [], []
    try:
        for rel, payload in changes.items():
            dest = safe(project, rel)
            for parent in reversed(dest.parents):
                if not parent.exists():
                    parent.mkdir()
                    dirs.append(parent)
            with dest.open("xb") as out:
                created.append(dest)
                if isinstance(payload, bytes):
                    out.write(payload)
                else:
                    with payload.open("rb") as src:
                        shutil.copyfileobj(src, out)
                    shutil.copymode(payload, dest)
        agents = safe(project, "AGENTS.md")
        if (agents.read_bytes() if agents.exists() else None) != original:
            raise ValueError("AGENTS.md changed during setup")
        if original != index:
            with tempfile.NamedTemporaryFile(dir=project, delete=False) as out:
                temp = Path(out.name)
                created.append(temp)
                out.write(index)
            if original is not None:
                shutil.copymode(agents, temp)
            temp.replace(agents)
    except BaseException:
        for path in reversed(created):
            path.unlink(missing_ok=True)
        for directory in reversed(dirs):
            if not any(directory.iterdir()):
                directory.rmdir()
        raise


def setup(args, library):
    if not args.rule and not args.skill:
        raise ValueError("select at least one rule or skill")
    if args.project.is_symlink():
        raise ValueError("project directory must not be a symlink")
    project = args.project.resolve()
    if project in {Path.home().resolve(), Path(project.anchor), library}:
        raise ValueError("choose a project directory separate from the library, home, and filesystem root")
    if project.exists() and not project.is_dir():
        raise ValueError("project path is not a directory")

    files = prepare(args.rule, library) if args.rule else {}
    new_index = files.pop("AGENTS.md", "")
    agents = safe(project, "AGENTS.md")
    original = agents.read_bytes() if agents.exists() else None
    index = merge((original or b"").decode("utf-8"), new_index).encode("utf-8")
    changes = {Path(key): value.encode() for key, value in files.items()
               if not unchanged(safe(project, key), value.encode())}

    chosen = selection(library, args.skill)
    pending, reused = {}, []
    for name, spec in chosen.items():
        dest = safe(project, SKILLS / name / "SKILL.md")
        if dest.parent.exists():
            check_skill(dest.parent, name, spec)
            for item in spec.get("shared", []):
                if not safe(project, SKILLS / "_shared" / Path(item).name).is_file():
                    raise ValueError(f"missing support file for existing {name}")
            reused.append(name)
        else:
            pending[name] = spec

    commands = {entry["command"] for entry in chosen.values() if "command" in entry}
    missing = [cmd for cmd in sorted(commands) if not shutil.which(cmd)
               and not (project / "node_modules" / ".bin" / cmd).is_file()]
    report = {
        "project": str(project), "index": str(agents), "rules": list(files),
        "selected_skills": list(dict.fromkeys(args.skill)),
        "install": list(pending), "reuse": reused,
        "prerequisites": sorted({s["requires"] for s in chosen.values() if "requires" in s}),
        "commands_not_found": missing, "index_changed": original != index, "applied": False,
    }
    if not args.apply:
        return report
    with tempfile.TemporaryDirectory() as work:
        for name, spec in pending.items():
            staged = stage(name, spec, library, Path(work), args.offline)
            for rel, src in staged.items():
                target = SKILLS / rel
                if target in changes and changes[target].read_bytes() != src.read_bytes():
                    raise ValueError(f"conflicting support files for {target}")
                path = safe(project, target)
                if not path.exists() or not unchanged(path, src.read_bytes()):
                    changes[target] = src
        write_project(project, changes, index, original)
    for name in chosen:
        check_skill(project / SKILLS / name, name, chosen[name])
    if agents.read_bytes() != index or any((project / key).read_bytes() != value.encode()
                                            for key, value in files.items()):
        raise ValueError("project verification failed")
    report["applied"] = True
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--library", type=Path, help="trusted agents-rule-books checkout")
    commands = parser.add_subparsers(dest="command", required=True)
    view = commands.add_parser("catalog", help="list domains or their tasks")
    view.add_argument("domains", nargs="*")
    build = commands.add_parser("setup", help="preview a project setup, then add --apply to write")
    build.add_argument("project", type=Path)
    build.add_argument("--rule", action="append", default=[], metavar="DOMAIN/KEY")
    build.add_argument("--skill", action="append", default=[], metavar="DOMAIN/NAME")
    build.add_argument("--offline", type=Path, help="use a trusted local source mirror only")
    build.add_argument("--apply", action="store_true")
    args = parser.parse_args()
    base = Path(__file__).resolve()
    library = (args.library or base.parent.joinpath("../../../..")).resolve()
    if not (library / "catalog.json").is_file():
        parser.error("pass --library PATH to a trusted agents-rule-books checkout")
    try:
        data = describe(library, args.domains) if args.command == "catalog" else setup(args, library)
    except (OSError, ValueError, KeyError, subprocess.SubprocessError) as exc:
        parser.error(str(exc))
    print(json.dumps(data, indent=2))


if __name__ == "__main__":
    main()
