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
from rules import HEADER, prepare
from sources import check_skill, stage
from policy import describe, profiles, resolve_skill_ids, selection
import project_lock as locks
from project_lock import SKILLS, BEGIN, END, LOCK, safe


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


def write_project(project, changes, replace, metadata):
    """Move previous versions aside on the same filesystem until verification succeeds."""
    created, dirs, backups = [], [], []
    try:
        for folder in reversed([project, *project.parents]):
            if not folder.exists():
                folder.mkdir()
                dirs.append(folder)
        with tempfile.TemporaryDirectory(dir=project) as tmp:
            try:
                for rel, (original, new) in metadata.items():
                    path = safe(project, rel)
                    if (path.read_bytes() if path.exists() else None) != original:
                        raise ValueError(f"{rel} changed during setup")
                    if original != new:
                        changes[Path(rel)] = new
                        if original is not None:
                            replace.append(Path(rel))
                for rel in replace:
                    dest = safe(project, rel)
                    backup = Path(tmp) / str(len(backups))
                    dest.rename(backup)
                    backups.append((dest, backup))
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
                for dest, backup in backups:
                    if backup.is_file() and dest.is_file():
                        shutil.copymode(backup, dest)
                issues = locks.drift(project, locks.decode(metadata[LOCK][1]))
                if issues:
                    raise ValueError(f"verification failed for {issues}")
            except BaseException:
                for path in reversed(created):
                    path.unlink(missing_ok=True)
                for folder in reversed(dirs):
                    if folder != project and project in folder.parents and not any(folder.iterdir()):
                        folder.rmdir()
                for dest, backup in reversed(backups):
                    backup.rename(dest)
                raise
    except BaseException:
        for folder in reversed(dirs):
            if folder.exists() and not any(folder.iterdir()):
                folder.rmdir()
        raise


def outdated(library, lock):
    changes = []
    for key, expected in lock["rules"].items():
        try:
            text = prepare([key], library)[f".agent-rules/{key}.md"]
            if locks.digest(text.encode()) != expected:
                changes.append(key)
        except (ValueError, KeyError, OSError):
            changes.append(key)
    if lock["rules"] and not changes:
        generated = prepare(list(lock["rules"]), library)["AGENTS.md"]
        if locks.index_digest(generated.encode()) != lock["index"]:
            changes.append("AGENTS.md")
    for key, info in lock["skills"].items():
        try:
            spec = next(iter(selection(library, [key]).values()))
            if info["revision"] == "pre-existing":
                continue
            if locks.record(spec, library, info["checksum"]) != info:
                changes.append(key)
        except (ValueError, KeyError, OSError):
            changes.append(key)
    return changes


def read_if_present(path):
    return path.read_bytes() if path.exists() else None


def setup(args, library):
    if args.project.is_symlink():
        raise ValueError("project directory must not be a symlink")
    project = args.project.resolve()
    if project in {Path.home().resolve(), Path(project.anchor), library}:
        raise ValueError("choose a separate project directory")
    if project.exists() and not project.is_dir():
        raise ValueError("project path is not a directory")

    original_lock = read_if_present(safe(project, LOCK))
    old = locks.decode(original_lock) if original_lock is not None else None
    if args.command in {"check", "update"} and not old:
        raise ValueError("project has no agents-lock.json")
    if args.command == "check":
        return {"drift": locks.drift(project, old), "outdated": outdated(library, old)}

    frozen = locks.decode(args.from_lock.read_bytes()) if args.command == "restore" else None
    if not frozen:
        args.skill = resolve_skill_ids(args.skill, old["skills"] if old else {})
    updating = set(args.skill) if args.command == "update" else set()
    issues = locks.drift(project, old) if old else []
    if issues and not frozen:
        raise ValueError(f"locally changed or missing locked files: {issues}")
    if frozen and "AGENTS.md" in issues and (project / "AGENTS.md").exists():
        raise ValueError("locally changed project index")
    if frozen or updating:
        base = frozen or old
        if updating - set(base["skills"]):
            raise ValueError("update requires an already locked skill ID")
        args.rule, args.skill = list(base["rules"]), list(base["skills"])
        args.profile = base["profile"]
        if frozen and outdated(library, frozen):
            raise ValueError("lock mismatch: supply a library checkout matching the locked revisions")
    elif args.profile:
        defaults = profiles(library, args.profile)["rules"]
        if set(args.exclude_rule) - set(defaults):
            raise ValueError("exclude only default profile rules")
        args.rule = [key for key in defaults if key not in args.exclude_rule] + args.rule
    elif args.exclude_rule:
        raise ValueError("--exclude-rule requires --profile")
    if not args.rule and not args.skill:
        raise ValueError("select at least one rule or approved skill")

    # A targeted skill update leaves the locked rules and the project index untouched.
    files = prepare(args.rule, library) if args.rule and not updating else {}
    new_index = files.pop("AGENTS.md", "")
    agents = safe(project, "AGENTS.md")
    original = read_if_present(agents)
    index = merge((original or b"").decode("utf-8"), new_index).encode("utf-8")
    changes, replace = {}, []
    for rel, text in files.items():
        path = safe(project, rel)
        key = rel[len(".agent-rules/"):-3]
        if (frozen and old and key in old["rules"] and key not in issues
                and old["rules"][key] != frozen["rules"][key]):
            replace.append(Path(rel))
            changes[Path(rel)] = text.encode()
        elif not unchanged(path, text.encode()):
            changes[Path(rel)] = text.encode()
    lock = locks.snapshot(files, index, args.profile, library)
    if frozen:
        lock["library_revision"] = frozen.get("library_revision")
    if old and (not args.rule or updating) and not frozen:
        lock.update({field: old[field] for field in ("index", "rules", "profile")})
    chosen = selection(library, [key for key in args.skill if not updating or key in updating])
    keys = {key.split("/")[1]: key for key in args.skill}
    pending, reused = {}, []
    previous = old["skills"] if old else {}
    if not frozen:
        lock["skills"].update(previous)
    for name, spec in chosen.items():
        key = keys[name]
        dest = safe(project, SKILLS / name / "SKILL.md")
        prior = (frozen["skills"] if frozen else previous).get(key)
        if frozen and prior["revision"] == "pre-existing" and not dest.is_file():
            raise ValueError(f"restore requires an existing project skill: {key}")
        if (frozen and key in previous and key not in issues and prior != previous[key]
                and "pre-existing" not in {prior["revision"], previous[key]["revision"]}):
            pending[name] = spec
            replace.append(SKILLS / name)
            continue
        if key in updating:
            if prior["revision"] == "pre-existing":
                raise ValueError(f"manual skill is not managed: {key}")
            if prior != locks.record(spec, library, prior["checksum"]):
                pending[name] = spec
                replace.append(SKILLS / name)
                continue
        if dest.parent.exists():
            check_skill(dest.parent, name, spec)
            shared = prior["shared"] if prior else [Path(p).name for p in spec.get("shared", [])]
            value = locks.installed(project, name, shared)
            if prior and prior["checksum"] != value:
                raise ValueError(f"locally modified skill: {key}")
            lock["skills"][key] = prior or {"revision": "pre-existing", "checksum": value,
                                           "shared": shared}
            reused.append(name)
        else:
            pending[name] = spec

    if frozen and lock["index"] != frozen["index"]:
        raise ValueError("rendered index differs from the lock")
    if old and not frozen and lock["rules"] == old["rules"] and not pending:
        lock["library_revision"] = old.get("library_revision")
    commands = {c for s in chosen.values() for c in s["dependencies"]["cli"]}
    missing = [c for c in sorted(commands) if not shutil.which(c)
               and not (project / "node_modules" / ".bin" / c).is_file()]
    report = {
        "project": str(project), "index": str(agents), "profile": args.profile,
        "rules": list(files), "selected_rules": list(lock["rules"]),
        "selected_skills": list(dict.fromkeys(args.skill)),
        "install": list(pending), "reuse": reused,
        "retained": [k for k in previous if not frozen and k not in args.skill],
        "update": sorted(updating), "replace": [p.as_posix() for p in replace],
        "dependencies": {keys[n]: s["dependencies"] for n, s in chosen.items()},
        "prerequisites": sorted({s["requires"] for s in chosen.values() if "requires" in s}),
        "commands_not_found": missing, "index_changed": original != index, "applied": False,
        "lock": str(project / LOCK), "unmanaged": [k for k, v in lock["skills"].items()
                                                if v["revision"] == "pre-existing"],
    }
    if not args.apply:
        return report
    with tempfile.TemporaryDirectory() as work:
        for name, spec in pending.items():
            staged = stage(name, spec, library, Path(work), args.offline)
            key = keys[name]
            lock["skills"][key] = locks.record(spec, library, locks.checksum(staged))
            for rel, src in staged.items():
                target = SKILLS / rel
                if target in changes and changes[target].read_bytes() != src.read_bytes():
                    raise ValueError(f"conflicting support files for {target}")
                path = safe(project, target)
                if SKILLS / name in replace and rel.parts[0] == name:
                    changes[target] = src
                elif SKILLS / name in replace and path.exists() and path.read_bytes() != src.read_bytes():
                    owners = {k for k, v in previous.items() if rel.name in v["shared"]}
                    if owners != {key}:
                        raise ValueError(f"cannot replace shared file {target}")
                    replace.append(target)
                    changes[target] = src
                elif not path.exists() or not unchanged(path, src.read_bytes()):
                    changes[target] = src
        locked_ids = args.skill if frozen else dict.fromkeys([*previous, *args.skill])
        lock["skills"] = {key: lock["skills"][key] for key in locked_ids}
        if frozen and lock != frozen:
            raise ValueError("staged content does not match the lock")
        if replace and old and locks.drift(project, old) != issues:
            raise ValueError("managed files changed during setup")
        write_project(project, changes, replace, {
            "AGENTS.md": (original, index), LOCK: (original_lock, locks.encode(lock))})
    report["applied"] = True
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--library", type=Path, help="trusted agents-rule-books checkout")
    commands = parser.add_subparsers(dest="command", required=True)
    view = commands.add_parser("catalog", help="list domains or approved tasks")
    view.add_argument("domains", nargs="*")
    view.add_argument("--review", action="store_true", help="include non-installable entries")
    commands.add_parser("profiles").add_argument("name", nargs="?")
    for action in ("setup", "restore", "update", "check"):
        cmd = commands.add_parser(action)
        cmd.add_argument("project", type=Path)
        if action == "check":
            continue
        cmd.add_argument("--apply", action="store_true")
        cmd.add_argument("--offline", type=Path, help="use a trusted local source mirror only")
        if action == "restore":
            cmd.add_argument("--from-lock", type=Path, required=True)
        else:
            cmd.add_argument("--skill", action="append", default=[], required=action == "update")
        if action == "setup":
            cmd.add_argument("--rule", action="append", default=[])
            cmd.add_argument("--profile")
            cmd.add_argument("--exclude-rule", action="append", default=[])
    args = parser.parse_args()
    base = Path(__file__).resolve()
    library = (args.library or base.parent.joinpath("../../../..")).resolve()
    if not (library / "catalog.json").is_file():
        parser.error("pass --library PATH to a trusted agents-rule-books checkout")
    try:
        if args.command == "catalog":
            data = describe(library, args.domains, args.review)
        elif args.command == "profiles":
            data = profiles(library, args.name)
        else:
            data = setup(args, library)
    except (OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError) as exc:
        parser.error(str(exc))
    print(json.dumps(data, indent=2))
    if args.command == "check" and (data["drift"] or data["outdated"]):
        sys.exit(1)


if __name__ == "__main__":
    main()
