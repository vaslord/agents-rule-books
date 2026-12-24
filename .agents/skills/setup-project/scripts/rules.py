"""Render project rules without copying source material or citations."""

import json
import re

HEADER = """# Project rules

Before starting, read only the files that match your current task.
Recheck this list when the task changes. If nothing matches, load nothing.

"""
CITATIONS = re.compile(r"(?: (?:· )?\[[^\]\n]+\]\[[\w-]+\])+$", re.MULTILINE)
UNSAFE_TEXT = re.compile(r"https?://|www\.|\]\[|\]\(|^\[.+?\]:|sources reviewed", re.I | re.M)


def catalog(directory):
    return json.loads((directory / "catalog.json").read_text(encoding="utf-8"))


def project_rule(path):
    body, marker, _ = path.read_text(encoding="utf-8").partition("\nSources reviewed ")
    if not marker:
        raise ValueError(f"missing review footer in {path}")
    clean = CITATIONS.sub("", body).rstrip()
    if not clean or UNSAFE_TEXT.search(clean):
        raise ValueError(f"unexpected link or citation in {path}")
    return clean + "\n"


def prepare(ids, library):
    domains = catalog(library)
    loaded = {}
    files = {}
    links = []
    for key in ids:
        # Keep commands from the original development-only catalog working.
        if key.partition("/")[0] in {"testing", "delivery", "workflow"}:
            key = "dev/" + key
        domain, _, rule = key.partition("/")
        if domain not in domains or not re.fullmatch(r"[a-z0-9-]+(?:/[a-z0-9-]+)+", key):
            raise ValueError(f"unknown rule ID {key!r}")
        folder = library / "domains" / domain
        if domain not in loaded:
            loaded[domain] = catalog(folder)
        if rule not in loaded[domain]:
            raise ValueError(f"unknown rule ID {key!r}")

        relative = f".agent-rules/{key}.md"
        if relative in files:
            continue
        trigger = loaded[domain][rule]
        if not trigger.strip() or UNSAFE_TEXT.search(trigger) or re.search(r"[\[\]\r\n]", trigger):
            raise ValueError(f"expected a plain task description for {key}")
        files[relative] = project_rule(folder / "rules" / f"{rule}.md")
        links.append(f"- [{trigger}]({relative})")
    files["AGENTS.md"] = HEADER + "\n".join(links) + "\n"
    return files
