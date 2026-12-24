"""Offline checks for the catalog and the project files an agent receives."""

import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CATALOG = json.loads((ROOT / "catalog.json").read_text(encoding="utf-8"))


def assemble(dest, *ids):
    return subprocess.run(
        [sys.executable, ROOT / "assemble.py", dest, *ids],
        cwd=dest.parent, capture_output=True, text=True,
    )


class LibraryTests(unittest.TestCase):
    def test_catalog_and_sources(self):
        rules = ROOT / "rules"
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        self.assertEqual(set(rules.rglob("*.md")), {rules / f"{key}.md" for key in CATALOG})
        for key, trigger in CATALOG.items():
            with self.subTest(rule=key):
                self.assertTrue(trigger.strip())
                self.assertIn(f"[{key}](rules/{key}.md)", readme)
                body = (rules / f"{key}.md").read_text(encoding="utf-8")
                self.assertRegex(body, r"Sources reviewed \d{4}-\d{2}-\d{2}\.")
                sources = set(re.findall(r"^\[([\w-]+)\]: https://\S+$", body, re.M))
                directives = re.findall(r"^- .+", body, re.M)
                self.assertTrue(directives)
                for line in directives:
                    refs = set(re.findall(r"\]\[([\w-]+)\]", line))
                    self.assertTrue(refs and refs <= sources, line)

    def test_selected_rules_only(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "project"
            ids = ["testing/e2e", "delivery/rollout"]
            result = assemble(out, *ids, ids[0])
            self.assertEqual(result.returncode, 0, result.stderr)
            index = (out / "AGENTS.md").read_text(encoding="utf-8")
            paths = [f".agent-rules/{key}.md" for key in ids]
            self.assertEqual(re.findall(r"\]\((.*?)\)", index), paths)
            files = {p.relative_to(out).as_posix() for p in out.rglob("*") if p.is_file()}
            self.assertEqual(files, {"AGENTS.md", *paths})
            for key, path in zip(ids, paths):
                self.assertIn(f"[{CATALOG[key]}]({path})", index)
                self.assertEqual((out / path).read_bytes(), (ROOT / f"rules/{key}.md").read_bytes())

    def test_rejects_unknown_rules_and_existing_projects(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "project"
            self.assertNotEqual(assemble(out, "testing/e2e", "unknown/id").returncode, 0)
            self.assertFalse(out.exists())
            out.mkdir()
            existing = out / "AGENTS.md"
            existing.write_text("Keep me", encoding="utf-8")
            self.assertNotEqual(assemble(out, "testing/e2e").returncode, 0)
            self.assertEqual(existing.read_text(encoding="utf-8"), "Keep me")
            self.assertEqual(list(out.iterdir()), [existing])
