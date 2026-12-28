"""Catalog visibility and approval gates shared by discovery and installation."""

import datetime
import json

from rules import catalog
from sources import SLUG, validate

STATUSES = {"approved", "candidate", "deprecated", "blocked"}


def metadata(entry):
    if entry.get("status") not in STATUSES:
        raise ValueError("missing or unknown approval status")
    for field in ("author", "origin", "when"):
        if not isinstance(entry.get(field), str) or not entry[field].strip():
            raise ValueError(f"missing {field}")
    datetime.date.fromisoformat(entry["reviewed_at"])
    if type(entry.get("verified_in_project")) is not bool:
        raise ValueError("expected a project verification flag")
    deps = entry["dependencies"]
    for field in ("cli", "mcp"):
        if not isinstance(deps[field], list) or not all(isinstance(s, str) and s for s in deps[field]):
            raise ValueError(f"invalid {field} dependencies")
    for field in ("credentials", "network", "paid_service"):
        if type(deps[field]) is not bool:
            raise ValueError(f"invalid {field} flag")
    validate(entry)


def load_domain(library, domain, review=False):
    if not SLUG.fullmatch(domain) or domain not in catalog(library):
        raise ValueError(f"unknown domain {domain!r}")
    folder = library / "domains" / domain
    entries = json.loads((folder / "skills.json").read_text(encoding="utf-8"))
    candidates = folder / "candidates.json"
    if review and candidates.exists():
        for key, spec in json.loads(candidates.read_text(encoding="utf-8")).items():
            if key in entries or spec["status"] != "candidate":
                raise ValueError(f"invalid candidate {domain}/{key}")
            entries[key] = spec
    return entries


def describe(library, domains, review=False):
    if not domains:
        return catalog(library)
    result = {}
    for domain in domains:
        skills = {}
        for name, spec in load_domain(library, domain, review).items():
            if not review and spec.get("status") != "approved":
                continue
            metadata(spec)
            skills[name] = spec if review else {"when": spec["when"], "dependencies": spec["dependencies"]}
        result[domain] = {"rules": catalog(library / "domains" / domain), "skills": skills}
    return result


# Only these IDs moved. Never expose a new web skill under dev by accident.
WEB_ALIASES = {
    "dev/" + name: "web-dev/" + name
    for name in ("playwright-cli", "vercel-react-best-practices", "vercel-react-view-transitions")
}


def canonical_skill(key):
    return WEB_ALIASES.get(key, key)


def resolve_skill_ids(ids, locked):
    """Keep the original key in existing locks and use canonical IDs in new ones."""
    existing = {canonical_skill(key): key for key in locked}
    return list(dict.fromkeys(existing.get(key, key) for key in map(canonical_skill, ids)))


def selection(library, ids):
    skills = {}
    for key in dict.fromkeys(map(canonical_skill, ids)):
        domain, _, name = key.partition("/")
        spec = load_domain(library, domain).get(name)
        if not SLUG.fullmatch(name) or not spec:
            raise ValueError(f"unknown skill ID or not approved: {key!r}")
        if spec.get("status") != "approved":
            raise ValueError(f"skill is not approved: {key!r}")
        metadata(spec)
        if name in skills:
            raise ValueError(f"conflicting skill name {name}")
        skills[name] = spec
    return skills


def profiles(library, name=None):
    folder = library / "profiles"
    index = json.loads((folder / "index.json").read_text(encoding="utf-8"))
    if not name:
        return index
    if not SLUG.fullmatch(name) or name not in index:
        raise ValueError(f"unknown profile {name!r}")
    data = json.loads((folder / f"{name}.json").read_text(encoding="utf-8"))
    for field in ("rules", "optional_rules", "suggested_skills"):
        if not isinstance(data[field], list) or not all(isinstance(x, str) for x in data[field]):
            raise ValueError(f"invalid profile field {field}")
    # Recommendations never become install arguments.
    data["suggested_skills"] = [key for key in data["suggested_skills"]
                                if load_domain(library, key.partition("/")[0])
                                .get(key.partition("/")[2], {}).get("status") == "approved"]
    return data
