"""Stage pinned skill sources without executing their installers."""

import hashlib
import io
import os
import re
import shutil
import subprocess
import urllib.request
import zipfile
from pathlib import Path

SLUG = re.compile(r"[a-z0-9][a-z0-9-]*")


def relative(value):
    parts = value.split("/")
    if any(p in {"", ".", "..", ".git"} or not re.fullmatch(r"[a-zA-Z0-9_.-]+", p)
           for p in parts):
        raise ValueError(f"invalid catalog path {value!r}")
    return Path(*parts)


def validate(spec):
    repo = spec.get("repo")
    if repo and not re.fullmatch(r"[\w.-]+/[\w.-]+", repo):
        raise ValueError("invalid GitHub repository")
    if repo:
        relative(repo)
    if "release" in spec:
        relative(spec["release"])
        if not repo or not re.fullmatch("[a-f0-9]{64}", spec["sha256"]):
            raise ValueError("invalid release pin")
    else:
        relative(spec["path"])
        if repo and not re.fullmatch("[0-9a-f]{40}", spec["ref"]):
            raise ValueError("expected an immutable Git revision")
    for item in spec.get("required", []):
        relative(item)
    for item in spec.get("shared", []):
        if relative(item).parent.name != "_shared" or not item.endswith(".md"):
            raise ValueError("invalid support file")


def check_name(path, expected):
    front = path.read_text(encoding="utf-8-sig").split("---", 2)
    if len(front) != 3 or front[0] or not re.search(
            rf"""^name:\s*['"]?{re.escape(expected)}['"]?\s*$""", front[1], re.M):
        raise ValueError(f"invalid skill name for {expected} in {path}")
    if not re.search(r"^description:[ \t]*\S", front[1], re.M):
        raise ValueError(f"missing description for {expected}")


def check_skill(folder, expected, spec):
    check_name(folder / "SKILL.md", expected)
    for item in spec.get("required", []):
        path = folder / relative(item)
        if (not path.exists() or path.is_symlink() or folder.resolve() not in path.resolve().parents
                or (path.is_dir() and not any(path.iterdir()))):
            raise ValueError(f"missing or unsafe support path for {expected}: {item}")


def checkout(spec, paths, temp, offline):
    """Use a read-only mirror or a sparse fetch of only the requested upstream paths."""
    repo, rev = spec["repo"], spec["ref"]
    if offline:
        return offline / repo / rev
    root = temp / "git" / repo / rev

    env = os.environ.copy()
    if env.get("SSL_CERT_FILE"):
        env.setdefault("GIT_SSL_CAINFO", env["SSL_CERT_FILE"])

    def git(*args):
        subprocess.run(["git", "-C", str(root), *args], check=True, timeout=180,
                       env=env, stdout=subprocess.DEVNULL, stdin=subprocess.DEVNULL)

    patterns = ["/" + path for path in paths]

    if not root.exists():
        root.mkdir(parents=True)
        git("init", "--quiet")
        git("remote", "add", "origin", f"https://github.com/{repo}.git")
        git("config", "remote.origin.promisor", "true")
        git("config", "remote.origin.partialclonefilter", "blob:none")
        git("fetch", "--quiet", "--no-tags", "--depth=1", "--filter=blob:none", "origin", rev)
        # A detached sparse checkout prefetches selected blobs in one batch.
        git("sparse-checkout", "set", "--no-cone", *patterns)
        git("checkout", "--quiet", "--detach", rev)
    else:
        git("sparse-checkout", "add", *patterns)
    return root


def unpack_release(spec, name, temp, offline):
    repo, asset = spec["repo"], spec["release"]
    if offline:
        data = (offline / repo / asset).read_bytes()
    else:
        url = f"https://github.com/{repo}/releases/download/{asset}"
        with urllib.request.urlopen(url, timeout=60) as response:
            data = response.read(32 * 1024 * 1024)
    if hashlib.sha256(data).hexdigest() != spec["sha256"]:
        raise ValueError(f"checksum mismatch for {name}")
    root = temp / "releases" / name
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        for entry in archive.infolist():
            if entry.is_dir():
                continue
            target = root / relative(entry.filename)
            target.parent.mkdir(parents=True, exist_ok=True)
            with archive.open(entry) as src, target.open("xb") as dst:
                shutil.copyfileobj(src, dst)
    return root / name if (root / name / "SKILL.md").is_file() else root


def stage(name, spec, library, temp, offline):
    """Return a map of destination paths to staged, regular files."""
    validate(spec)
    result = {}
    if "release" in spec:
        folder = unpack_release(spec, name, temp, offline)
    else:
        shared = spec.get("shared", [])
        paths = [spec["path"], *shared]
        root = checkout(spec, paths, temp, offline) if spec.get("repo") else library
        for item in paths:
            src = root / item
            if src.is_symlink() or root.resolve() not in src.resolve().parents:
                raise ValueError(f"unsafe source {item}")
        folder = root / spec["path"]
        for item in shared:
            extra = root / item
            if not extra.is_file():
                raise ValueError(f"missing support file {item}")
            result[Path("_shared") / extra.name] = extra
    if not folder.is_dir():
        raise ValueError(f"missing skill directory {folder}")
    for child in folder.rglob("*"):
        if child.is_symlink() or ".git" in child.relative_to(folder).parts:
            raise ValueError(f"unexpected link or repository in {name}")
        if child.is_file():
            result[Path(name) / child.relative_to(folder)] = child
    check_skill(folder, name, spec)
    return result
