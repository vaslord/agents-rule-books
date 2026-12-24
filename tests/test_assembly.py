"""Offline checks for domain catalogs, source attribution and project output."""

import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOMAINS = ROOT / "domains"


def read(path):
    return path.read_text(encoding="utf-8")


INDEX = json.loads(read(ROOT / "catalog.json"))
CATALOG = {
    f"{domain}/{key}": trigger
    for domain in INDEX
    for key, trigger in json.loads(read(DOMAINS / domain / "catalog.json")).items()
}


def assemble(dest, *ids):
    return subprocess.run(
        [sys.executable, ROOT / "assemble.py", dest, *ids],
        cwd=dest.parent, capture_output=True, text=True,
    )


class LibraryTests(unittest.TestCase):
    def test_domain_catalogs_and_sources(self):
        self.assertEqual(set(INDEX), {p.name for p in DOMAINS.iterdir() if p.is_dir()})
        readme = read(ROOT / "README.md")
        for domain in INDEX:
            folder = DOMAINS / domain
            self.assertIn(f"(domains/{domain}/SKILLS.md)", readme)
            self.assertIn("https://", read(folder / "SKILLS.md"))
            self.assertTrue(any((folder / "rules").rglob("*.md")))
        files = set()
        for key, trigger in CATALOG.items():
            with self.subTest(rule=key):
                domain, name = key.split("/", 1)
                path = DOMAINS / domain / "rules" / (name + ".md")
                files.add(path)
                self.assertTrue(trigger.strip())
                body = read(path)
                self.assertRegex(body, r"Sources reviewed \d{4}-\d{2}-\d{2}\.")
                sources = dict(re.findall(r"^\[([\w-]+)\]: (\S+)$", body, re.M))
                for url in sources.values():
                    if not url.startswith("https://"):
                        self.assertTrue((path.parent / url).is_file(), url)
                directives = re.findall(r"^- .+", body, re.M)
                self.assertTrue(directives)
                for line in directives:
                    refs = set(re.findall(r"\]\[([\w-]+)\]", line))
                    self.assertTrue(refs and refs <= sources.keys(), line)
        self.assertEqual(files, set(DOMAINS.glob("*/rules/**/*.md")))

    def test_all_project_files_are_free_of_citations(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "project"
            result = assemble(out, *CATALOG)
            self.assertEqual(result.returncode, 0, result.stderr)
            index = read(out / "AGENTS.md")
            expected = [f"- [{trigger}](.agent-rules/{key}.md)" for key, trigger in CATALOG.items()]
            self.assertEqual(re.findall(r"^- .+", index, re.M), expected)
            self.assertNotRegex(index, r"(?i)source links|bibliography|sources reviewed")
            for path in out.rglob("*.md"):
                text = read(path)
                self.assertNotRegex(text, r"(?i)https?://|www\.|sources reviewed|\]\[|SKILLS?\.md|\d{4}-\d{2}-\d{2}")
                if path.name != "AGENTS.md":
                    self.assertNotIn("](", text)
                    self.assertRegex(text, r"(?m)^- .+")
            e2e = read(out / ".agent-rules/dev/testing/e2e.md")
            self.assertIn("Avoid fixed sleeps.", e2e)
            self.assertNotIn("Playwright", e2e)
            self.assertNotIn("Vercel", e2e)

    def test_readme_example_is_exact_and_selective(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "project"
            ids = ["dev/testing/e2e", "design/interface-review", "copywriting/page-copy"]
            result = assemble(out, *ids, "testing/e2e")
            self.assertEqual(result.returncode, 0, result.stderr)
            sample = read(ROOT / "README.md").split("```md\n")[1].split("```")[0]
            self.assertEqual(read(out / "AGENTS.md"), sample)
            files = {p.relative_to(out).as_posix() for p in out.rglob("*") if p.is_file()}
            self.assertEqual(files, {"AGENTS.md", "agents-lock.json"} | {f".agent-rules/{key}.md" for key in ids})

    def test_legacy_ids_and_duplicate_rules(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "project"
            result = assemble(out, "testing/e2e", "dev/testing/e2e", "testing/e2e")
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(read(out / "AGENTS.md").count(".agent-rules/dev/testing/e2e.md"), 1)

    def test_rejects_unknown_rules_and_existing_projects(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "project"
            for bad in ["unknown/id", "dev/testing/missing", "dev/../docs"]:
                self.assertNotEqual(assemble(out, "testing/e2e", bad).returncode, 0)
                self.assertFalse(out.exists())
            out.mkdir()
            existing = out / "AGENTS.md"
            existing.write_text("Keep me", encoding="utf-8")
            self.assertNotEqual(assemble(out, "testing/e2e").returncode, 0)
            self.assertEqual(read(existing), "Keep me")
            self.assertEqual(list(out.iterdir()), [existing])
