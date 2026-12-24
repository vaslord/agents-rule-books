"""Portable, deterministic selection snapshots. No project paths, prompts or secrets."""

import hashlib
import json
import re
import subprocess
from pathlib import Path


LOCK = "agents-lock.json"
SKILLS = Path(".agents/skills")
BEGIN = "<!-- setup-project:start -->"
END = "<!-- setup-project:end -->"


def safe(root, rel):
    path = root
    for part in Path(rel).parts:
        if part in {"..", "."} or Path(part).is_absolute():
            raise ValueError(f"invalid relative path {rel}")
        path = path / part
        if path.is_symlink():
            raise ValueError(f"refusing to write through link {path}")
    return path


def digest(data):
    return hashlib.sha256(data).hexdigest()


def encode(lock):
    return (json.dumps(lock, indent=2, ensure_ascii=False) + "\n").encode()


def library_revision(library):
    if library is None or not (library / ".git").exists():
        return None
    try:
        return subprocess.check_output(["git", "-C", str(library), "rev-parse", "--verify", "HEAD"],
                                       stderr=subprocess.DEVNULL, text=True, timeout=5).strip()
    except (OSError, subprocess.SubprocessError):
        return None


def decode(data):
    lock = json.loads(data)
    if not isinstance(lock, dict) or lock.get("version") != 1:
        raise ValueError("unsupported agents-lock.json")
    if lock["profile"] is not None and not re.fullmatch(r"[a-z0-9-]+", lock["profile"]):
        raise ValueError("invalid locked profile")
    if lock.get("library_revision") and not re.fullmatch(r"[a-f0-9]{40,64}", lock["library_revision"]):
        raise ValueError("invalid library revision")
    for group in ("rules", "skills"):
        if not isinstance(lock.get(group), dict):
            raise ValueError(f"invalid locked {group}")
        for key in lock[group]:
            if not re.fullmatch(r"[a-z0-9-]+(?:/[a-z0-9-]+)+", key):
                raise ValueError(f"invalid locked ID {key}")
    if bool(lock["rules"]) != bool(lock["index"]):
        raise ValueError("invalid managed rule index")
    for value in [*lock["rules"].values(), *([lock["index"]] if lock["index"] else [])]:
        if not re.fullmatch("[a-f0-9]{64}", value):
            raise ValueError("invalid rule checksum")
    for key, item in lock["skills"].items():
        if key.count("/") != 1 or not isinstance(item, dict):
            raise ValueError("invalid skill record")
        if not re.fullmatch(r"pre-existing|[a-f0-9]{40}|[a-f0-9]{64}", item["revision"]):
            raise ValueError("invalid skill revision")
        if not re.fullmatch(r"[a-f0-9]{64}", item["checksum"]):
            raise ValueError("invalid skill checksum")
        if not isinstance(item["shared"], list) or not all(
                re.fullmatch(r"[\w.-]+\.md", s) for s in item["shared"]):
            raise ValueError("invalid shared file")
    return lock


def index_digest(data):
    text = data.decode()
    if BEGIN in text or END in text:
        if text.count(BEGIN) != 1 or text.count(END) != 1 or text.index(BEGIN) > text.index(END):
            raise ValueError("invalid managed index")
        text = text.partition(BEGIN)[2].partition(END)[0]
    return digest(text.strip().encode())


def snapshot(files, index, profile=None, library=None):
    rules = {key[len(".agent-rules/"):-3]: digest(value.encode())
             for key, value in files.items() if key.startswith(".agent-rules/")}
    return {"version": 1, "profile": profile, "library_revision": library_revision(library),
            "index": index_digest(index) if rules else None,
            "rules": rules, "skills": {}}


def checksum(files):
    records = [(p.as_posix(), digest(f.read_bytes())) for p, f in files.items()]
    return digest(json.dumps(sorted(records), separators=(",", ":")).encode())


def installed(project, name, shared):
    folder = safe(project, SKILLS / name)
    if not folder.is_dir():
        raise ValueError(f"missing skill {name}")
    files = {}
    for path in folder.rglob("*"):
        if path.is_symlink():
            raise ValueError(f"unexpected symlink {path}")
        if path.is_file() and "__pycache__" not in path.relative_to(folder).parts:
            files[path.relative_to(folder.parent)] = path
    for item in shared:
        rel = Path("_shared") / item
        files[rel] = safe(project, SKILLS / rel)
    return checksum(files)


def revision(spec, library):
    if "ref" in spec:
        return spec["ref"]
    if "sha256" in spec:
        return spec["sha256"]
    path = library / spec["path"]
    return checksum({Path(path.name) / p.relative_to(path): p for p in path.rglob("*")
                     if p.is_file() and "__pycache__" not in p.parts})


def record(spec, library, value):
    return {"revision": revision(spec, library), "checksum": value,
            "source": spec.get("repo", "local"), "path": spec.get("release") or spec["path"],
            "shared": [Path(x).name for x in spec.get("shared", [])]}


def drift(project, lock):
    issues = []
    if lock["index"]:
        index = safe(project, "AGENTS.md")
        try:
            if not index.is_file() or index_digest(index.read_bytes()) != lock["index"]:
                issues.append("AGENTS.md")
        except (ValueError, OSError):
            issues.append("AGENTS.md")
    for key, expected in lock["rules"].items():
        path = safe(project, f".agent-rules/{key}.md")
        if not path.is_file() or digest(path.read_bytes()) != expected:
            issues.append(key)
    for key, item in lock["skills"].items():
        try:
            if installed(project, key.split("/")[1], item["shared"]) != item["checksum"]:
                issues.append(key)
        except (ValueError, OSError):
            issues.append(key)
    return issues
