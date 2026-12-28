"""Exercise the actual Codex setup command with disposable project and source trees."""

import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
import zipfile

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / ".agents/skills/setup-project/scripts/setup_project.py"


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def skill(name):
    return f"---\nname: {name}\ndescription: Test workflow.\n---\n\n# Example\n"


class SetupTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.work = Path(tmp.name)
        self.project = self.work / "new project"
        self.skills = self.project / ".agents/skills"
        self.index = self.project / "AGENTS.md"
        self.mirror = self.work / "mirror"
        self.library = ROOT
        self.env = dict(os.environ, HOME=str(self.work), GIT_CONFIG_NOSYSTEM="1",
                        GIT_CONFIG_GLOBAL=os.devnull, GIT_ALLOW_PROTOCOL="file")

    def command(self, *args, ok=True):
        res = subprocess.run([sys.executable, SCRIPT, "--library", self.library, *args],
                             cwd=self.work, env=self.env, text=True, capture_output=True)
        if ok:
            self.assertEqual(res.returncode, 0, res.stderr)
            return json.loads(res.stdout)
        self.assertNotEqual(res.returncode, 0, res.stdout)
        return res.stderr

    def setup(self, *args, **kwargs):
        return self.command("setup", self.project, *args, **kwargs)

    def test_domain_catalogs_and_dry_run(self):
        picks = []
        for domain in self.command("catalog"):
            result = self.command("catalog", domain)
            self.assertEqual(list(result), [domain])
            for name in result[domain]["skills"]:
                picks.extend(["--skill", f"{domain}/{name}"])
        self.assertFalse(self.setup(*picks)["applied"])
        self.assertFalse(self.project.exists())
        self.setup("--rule", "dev/testing/e2e", "--skill", "dev/missing", "--apply", ok=False)
        self.assertFalse(self.project.exists())

    def test_local_install_preserves_user_files_and_reuses_skill(self):
        original = b"# Local instructions\r\nKeep this.\r\n"
        self.project.mkdir()
        self.index.write_bytes(original)
        write(self.skills / "other/SKILL.md", skill("other"))
        args = ["--rule", "research/design-references", "--skill", "research/find-design-references",
                "--skill", "research/find-design-references", "--apply"]
        result = self.setup(*args)
        self.assertEqual(result["install"], ["find-design-references"])
        self.assertEqual({p.name for p in self.skills.iterdir()}, {"other", "find-design-references"})
        self.assertFalse((self.work / ".agents").exists())
        self.assertTrue(self.index.read_bytes().startswith(original))
        self.assertNotIn("https:", self.index.read_text())
        self.assertNotIn("SKILL.md", self.index.read_text())
        snapshot = {p: p.stat().st_mtime_ns for p in self.project.rglob("*")}
        again = self.setup(*args)
        self.assertFalse(again["index_changed"])
        self.assertEqual(again["reuse"], result["install"])
        self.assertEqual(snapshot, {p: p.stat().st_mtime_ns for p in self.project.rglob("*")})
        self.setup("--rule", "dev/testing/e2e", "--apply")
        self.assertTrue(self.index.read_bytes().startswith(original))
        self.assertNotIn("design-references", self.index.read_text())
        self.assertEqual(self.index.read_text().count("setup-project:start"), 1)
        self.assertTrue((self.skills / "other/SKILL.md").exists())

    def test_offline_support_files_and_failure_before_writes(self):
        manifest = json.loads((ROOT / "domains/docs/skills.json").read_text())["metabase-docs"]
        source = self.mirror / manifest["repo"] / manifest["ref"]
        folder = source / manifest["path"]
        write(folder / "SKILL.md", skill("metabase-docs"))
        for path in manifest["shared"]:
            write(source / path, "Style")
        args = ["--rule", "docs/user-guides", "--skill", "docs/metabase-docs",
                "--offline", self.mirror, "--apply"]
        self.setup(*args, ok=False)
        self.assertFalse(self.project.exists())
        for item in manifest["required"]:
            write(folder / item, "Details")
        self.setup(*args)
        for path in manifest["shared"]:
            self.assertEqual((self.skills / "_shared" / Path(path).name).read_text(), "Style")
        self.assertEqual((self.skills / "metabase-docs/review.md").read_text(), "Details")

    def test_conflicts_and_symlinks_leave_files_untouched(self):
        write(self.index, "# Keep my instructions")
        rule = self.project / ".agent-rules/dev/testing/e2e.md"
        write(rule, "Custom policy")
        self.setup("--rule", "dev/testing/e2e", "--apply", ok=False)
        self.assertEqual(rule.read_text(), "Custom policy")
        (self.project / ".agents").symlink_to(self.work, target_is_directory=True)
        self.setup("--skill", "research/find-design-references", "--apply", ok=False)
        self.assertFalse((self.work / "skills").exists())
        self.assertEqual(self.index.read_text(), "# Keep my instructions")

    def fixture_catalog(self, spec):
        self.library = self.work / "library"
        write(self.library / "catalog.json", '{"demo": "test"}')
        spec = {"author": "Test", "origin": "fixture", "when": "testing", "status": "approved",
                "reviewed_at": "2026-12-24", "verified_in_project": False,
                "dependencies": {"mcp": [], "cli": [], "credentials": False,
                                 "paid_service": False, "network": False}, **spec}
        write(self.library / "domains/demo/skills.json", json.dumps({"demo": spec}))

    @unittest.skipUnless(shutil.which("git"), "requires git")
    def test_pinned_git_install_only_selected_directory(self):
        repo = self.work / "upstream"
        write(repo / "skills/demo/SKILL.md", skill("demo"))
        write(repo / "skills/extra/SKILL.md", skill("extra"))
        write(repo / "skills/demo/references/guide.md", "Pinned version")

        def git(*args):
            return subprocess.check_output(["git", "-C", repo, *args], env=self.env, text=True).strip()

        git("init", "--quiet")
        git("config", "uploadpack.allowFilter", "true")
        git("add", ".")
        git("-c", "user.name=Test", "-c", "user.email=t@example.org", "commit", "-qm", "source")
        self.fixture_catalog({"repo": "test/demo", "ref": git("rev-parse", "HEAD"), "path": "skills/demo"})
        self.env.update(GIT_CONFIG_COUNT="1", GIT_CONFIG_KEY_0=f"url.{repo.as_uri()}.insteadOf",
                        GIT_CONFIG_VALUE_0="https://github.com/test/demo.git")
        self.setup("--skill", "demo/demo", "--apply")
        self.assertEqual([p.name for p in self.skills.iterdir()], ["demo"])
        self.assertEqual((self.skills / "demo/references/guide.md").read_text(), "Pinned version")

    def test_release_checksum_and_local_extraction(self):
        archive = self.mirror / "test/demo/v1/demo.zip"
        archive.parent.mkdir(parents=True)
        with zipfile.ZipFile(archive, "w") as data:
            data.writestr("demo/SKILL.md", skill("demo"))
        spec = {"repo": "test/demo", "release": "v1/demo.zip", "sha256": "0" * 64}
        self.fixture_catalog(spec)
        args = ["--skill", "demo/demo", "--offline", self.mirror, "--apply"]
        self.assertIn("checksum mismatch", self.setup(*args, ok=False))
        self.assertFalse(self.project.exists())
        spec["sha256"] = hashlib.sha256(archive.read_bytes()).hexdigest()
        self.fixture_catalog(spec)
        self.setup(*args)
        self.assertEqual((self.skills / "demo/SKILL.md").read_text(), skill("demo"))

    def test_profile_defaults_exclusions_and_review_gate(self):
        for name in self.command("profiles"):
            preset = self.command("profiles", name)
            extra = [] if preset["rules"] else ["--rule", preset["optional_rules"][0]]
            plan = self.setup("--profile", name, *extra)
            self.assertEqual(plan["selected_rules"], preset["rules"] or [extra[1]])
            self.assertEqual(plan["install"], [])
        plan = self.setup("--profile", "microservices", "--exclude-rule", "architecture/boundaries",
                          "--rule", "dev/delivery/rollout")
        self.assertEqual(plan["selected_rules"], ["dev/testing/service-contracts", "dev/delivery/rollout"])
        self.setup("--profile", "unknown", "--apply", ok=False)
        self.setup("--profile", "saas", "--exclude-rule", "dev/testing/e2e", "--apply", ok=False)
        domains = list(self.command("catalog"))
        review = self.command("catalog", *domains, "--review")
        visible = self.command("catalog", *domains)
        for domain, body in review.items():
            for name, spec in body["skills"].items():
                if spec["status"] == "approved":
                    self.assertIn(name, visible[domain]["skills"])
                    continue
                self.assertNotIn(name, visible[domain]["skills"])
                self.assertIn("not approved", self.setup("--skill", f"{domain}/{name}", "--apply", ok=False))
        self.assertFalse(self.project.exists())

    def test_missing_and_unapproved_status_rejected_even_with_direct_id(self):
        spec = {"path": "demo"}
        self.fixture_catalog(spec)
        write(self.library / "demo/SKILL.md", skill("demo"))
        manifest = self.library / "domains/demo/skills.json"
        original = json.loads(manifest.read_text())
        for status in ("blocked", "deprecated", "candidate", "unknown", None):
            original["demo"]["status"] = status
            if status is None:
                del original["demo"]["status"]
            write(manifest, json.dumps(original))
            self.assertIn("not approved", self.setup("--skill", "demo/demo", "--apply", ok=False))
            self.assertFalse(self.project.exists())

    def check_result(self, expected_status=0):
        proc = subprocess.run([sys.executable, SCRIPT, "--library", self.library, "check", self.project],
                              text=True, env=self.env, capture_output=True)
        self.assertEqual(proc.returncode, expected_status, proc.stderr)
        return json.loads(proc.stdout)

    def test_lock_is_portable_and_tracks_only_managed_content(self):
        write(self.index, "# User instructions\n")
        key = "research/find-design-references"
        self.setup("--profile", "research", "--rule", "research/design-references",
                   "--skill", key, "--apply")
        lock = self.project / "agents-lock.json"
        spec = json.loads(lock.read_bytes())
        self.assertNotIn(str(self.work), lock.read_text())
        self.assertEqual(spec["profile"], "research")
        self.assertEqual(list(spec["skills"]), [key])
        self.assertEqual(list(spec["rules"]), ["research/design-references"])
        clean = {"drift": [], "outdated": []}
        write(self.index, self.index.read_text() + "Additional local instructions.\n")
        self.assertEqual(self.check_result(), clean)
        clone = self.work / "clone"
        preview = self.command("restore", clone, "--from-lock", lock)
        self.assertEqual(preview["selected_skills"], [key])
        self.assertFalse(clone.exists())
        self.command("restore", clone, "--from-lock", lock, "--apply")
        self.assertEqual((clone / "agents-lock.json").read_bytes(), lock.read_bytes())
        self.assertNotIn("User instructions", (clone / "AGENTS.md").read_text())
        self.assertEqual(self.command("check", clone), clean)
        self.setup("--rule", "product/acceptance", "--apply")
        self.assertEqual(list(json.loads(lock.read_text())["skills"]), [key])
        write(self.index, self.index.read_text().replace("Before starting", "Before reading"))
        (self.project / ".agent-rules/product/acceptance.md").unlink()
        write(self.skills / "find-design-references/extra.txt", "My notes")
        self.assertCountEqual(self.check_result(1)["drift"], ["AGENTS.md", "product/acceptance", key])
        self.setup("--rule", "product/acceptance", "--apply", ok=False)
        self.assertIn("Before reading", self.index.read_text())

    def test_selective_update_and_rollback(self):
        baseline = ROOT
        self.library = self.work / "library"
        shutil.copytree(ROOT / "domains", self.library / "domains")
        shutil.copy(ROOT / "catalog.json", self.library)
        key = "research/find-design-references"
        local = self.skills / "find-design-references/SKILL.md"
        source = self.library / "domains/research/skills/find-design-references/SKILL.md"
        self.setup("--rule", "product/acceptance", "--skill", key, "--apply")
        old = local.read_bytes()
        lock = self.project / "agents-lock.json"
        previous = self.work / "original.json"
        shutil.copy(lock, previous)
        self.command("update", self.project, "--skill", "dev/playwright-cli", "--apply", ok=False)
        write(source, source.read_text() + "\n# New version\n")
        self.assertEqual(self.check_result(1), {"drift": [], "outdated": [key]})
        self.command("restore", self.work / "invalid", "--from-lock", previous, "--apply", ok=False)
        self.assertFalse((self.work / "invalid").exists())
        preview = self.command("update", self.project, "--skill", key)
        self.assertIn(".agents/skills/find-design-references", preview["replace"])
        self.assertEqual(local.read_bytes(), old)
        write(local, "User content")
        self.command("update", self.project, "--skill", key, "--apply", ok=False)
        self.assertEqual(local.read_text(), "User content")
        local.write_bytes(old)
        self.command("update", self.project, "--skill", key, "--apply")
        self.assertEqual(local.read_bytes(), source.read_bytes())
        self.assertEqual(self.check_result(), {"drift": [], "outdated": []})
        self.assertNotEqual(lock.read_bytes(), previous.read_bytes())
        self.library = baseline
        self.command("restore", self.project, "--from-lock", previous, "--apply")
        self.assertEqual(lock.read_bytes(), previous.read_bytes())
        self.assertEqual(local.read_bytes(), old)

    def test_existing_skill_is_never_replaced_or_silently_downloaded(self):
        local = self.skills / "find-design-references/SKILL.md"
        write(local, skill("find-design-references"))
        key = "research/find-design-references"
        self.assertEqual(self.setup("--skill", key, "--apply")["unmanaged"], [key])
        self.assertEqual(self.check_result(), {"drift": [], "outdated": []})
        self.command("update", self.project, "--skill", key, "--apply", ok=False)
        lock = self.project / "agents-lock.json"
        self.command("restore", self.work / "copy", "--from-lock", lock, "--apply", ok=False)
        self.assertFalse((self.work / "copy").exists())
        self.assertEqual(local.read_text(), skill("find-design-references"))

    def test_restore_cannot_install_candidate_or_accept_tampered_content(self):
        self.setup("--skill", "research/find-design-references", "--apply")
        original = json.loads((self.project / "agents-lock.json").read_text())
        lock = self.work / "modified.json"
        target = self.work / "copy"
        record = original["skills"]["research/find-design-references"]
        record["checksum"] = "0" * 64
        write(lock, json.dumps(original))
        self.command("restore", target, "--from-lock", lock, "--apply", ok=False)
        self.assertFalse(target.exists())
        original["skills"] = {"product/prototype": record}
        write(lock, json.dumps(original))
        self.command("restore", target, "--from-lock", lock, "--apply", ok=False)
        self.assertFalse(target.exists())

    def test_updating_one_skill_keeps_other_pins_and_changed_library_rules(self):
        self.fixture_catalog({"path": "demo"})
        write(self.library / "domains/demo/catalog.json", '{"rules": "Running a test"}')
        rule = self.library / "domains/demo/rules/rules.md"
        write(rule, "# Test\n\n- Original\n\nSources reviewed 2026-12-24.\n")
        manifest = self.library / "domains/demo/skills.json"
        specs = json.loads(manifest.read_text())
        specs["other"] = {**specs["demo"], "path": "other"}
        write(manifest, json.dumps(specs))
        for name in specs:
            write(self.library / name / "SKILL.md", skill(name))
        self.setup("--rule", "demo/rules", "--skill", "demo/demo", "--skill", "demo/other", "--apply")
        for name in specs:
            write(self.library / name / "SKILL.md", skill(name) + "Changed\n")
        write(rule, rule.read_text().replace("Original", "Changed"))
        self.command("update", self.project, "--skill", "demo/demo", "--apply")
        self.assertIn("Changed", (self.skills / "demo/SKILL.md").read_text())
        self.assertEqual((self.skills / "other/SKILL.md").read_text(), skill("other"))
        self.assertIn("Original", (self.project / ".agent-rules/demo/rules.md").read_text())
        self.assertEqual(self.check_result(1), {"drift": [], "outdated": ["demo/rules", "demo/other"]})

    def test_failed_write_rolls_back_existing_files_and_lock(self):
        sys.path.insert(0, str(SCRIPT.parent))
        self.addCleanup(sys.path.remove, str(SCRIPT.parent))
        from setup_project import write_project
        self.setup("--skill", "research/find-design-references", "--apply")
        lock = self.project / "agents-lock.json"
        before = {p: p.read_bytes() for p in self.project.rglob("*") if p.is_file()}
        folder = Path(".agents/skills/find-design-references")
        with self.assertRaises(FileNotFoundError):
            write_project(self.project, {folder / "SKILL.md": b"New", folder / "second": self.work / "missing"},
                          [folder], {"AGENTS.md": (before[self.index], b"New"),
                                     "agents-lock.json": (before[lock], b"New lock")})
        self.assertEqual(before, {p: p.read_bytes() for p in self.project.rglob("*") if p.is_file()})

    def test_domain_modeling_is_explicit_local_and_reproducible(self):
        key = "architecture/domain-modeling"
        args = ["--profile", "microservices", "--rule", "architecture/glossary",
                "--offline", self.mirror]
        self.setup(*args, "--apply")
        self.assertFalse(self.skills.exists())
        original = self.index.read_bytes()
        self.assertNotIn(b"https://", original)
        result = self.setup(*args, "--skill", key, "--apply")
        self.assertEqual(result["install"], ["domain-modeling"])
        self.assertEqual(self.index.read_bytes(), original)
        self.assertNotIn(b"domain-modeling", original)
        self.assertFalse((self.project / "GLOSSARY.md").exists())
        self.assertFalse((self.project / "docs/adr").exists())
        self.assertEqual([p.name for p in self.skills.iterdir()], ["domain-modeling"])
        folder = self.skills / "domain-modeling"
        for name in ("SKILL.md", "LICENSE", "references/glossary.md", "references/decisions.md"):
            self.assertEqual((folder / name).read_bytes(),
                             (ROOT / "domains/architecture/skills/domain-modeling" / name).read_bytes())
        lock = self.project / "agents-lock.json"
        record = json.loads(lock.read_bytes())["skills"][key]
        self.assertEqual(record["source"], "local")
        self.assertRegex(record["revision"], "^[a-f0-9]{64}$")
        clone = self.work / "copy"
        self.command("restore", clone, "--from-lock", lock, "--offline", self.mirror, "--apply")
        self.assertEqual(self.command("check", clone), {"drift": [], "outdated": []})
        self.assertEqual(self.setup(*args, "--skill", key, "--apply")["reuse"], ["domain-modeling"])
        write(folder / "references/decisions.md", "Custom decision guide")
        self.assertEqual(self.check_result(1)["drift"], [key])

    def test_domain_modeling_does_not_replace_an_incompatible_local_copy(self):
        folder = self.skills / "domain-modeling"
        write(folder / "SKILL.md", skill("domain-modeling"))
        write(folder / "ADR-FORMAT.md", "Existing conventions")
        self.setup("--skill", "architecture/domain-modeling", "--apply", ok=False)
        self.assertEqual((folder / "ADR-FORMAT.md").read_text(), "Existing conventions")
        self.assertFalse((folder / "references").exists())
        self.assertFalse((self.project / "agents-lock.json").exists())

    def test_godot_profile_is_opt_in_and_keeps_reference_files(self):
        plan = self.setup("--profile", "godot")
        self.assertEqual(plan["install"], [])
        self.assertEqual(plan["selected_rules"], ["dev/workflow/verification"])
        entries = self.command("catalog", "game-dev", "--review")["game-dev"]["skills"]
        self.assertEqual(len(entries), 60)
        self.assertEqual({s["repo"] for s in entries.values()}, {"jame581/GodotPrompter"})
        self.assertEqual(len({s["ref"] for s in entries.values()}), 1)
        for name, spec in entries.items():
            self.assertEqual(spec["path"], "skills/" + name)
            self.assertEqual(spec["status"], "approved")
        spec = entries["godot-testing"]
        folder = self.mirror / spec["repo"] / spec["ref"] / spec["path"]
        write(folder / "SKILL.md", skill("godot-testing"))
        args = ("--profile", "godot", "--skill", "game-dev/godot-testing",
                "--offline", self.mirror, "--apply")
        self.assertIn("support path", self.setup(*args, ok=False))
        self.assertFalse(self.project.exists())
        for rel in spec["required"]:
            write(folder / rel, "reference")
        self.assertEqual(self.setup(*args)["install"], ["godot-testing"])
        self.assertEqual(list(self.skills.iterdir()), [self.skills / "godot-testing"])
        self.assertTrue((self.skills / "godot-testing/gut-reference.md").is_file())
        self.assertEqual(self.command("check", self.project), {"drift": [], "outdated": []})

    def test_web_aliases_preserve_old_locks_and_avoid_duplicate_installs(self):
        catalogs = self.command("catalog", "dev", "web-dev")
        for name in ("playwright-cli", "vercel-react-best-practices", "vercel-react-view-transitions"):
            self.assertNotIn(name, catalogs["dev"]["skills"])
            self.assertIn(name, catalogs["web-dev"]["skills"])
            plan = self.setup("--skill", "dev/" + name, "--skill", "web-dev/" + name)
            self.assertEqual(plan["selected_skills"], ["web-dev/" + name])
        old, new = "dev/playwright-cli", "web-dev/playwright-cli"
        spec = self.command("catalog", "web-dev", "--review")["web-dev"]["skills"]["playwright-cli"]
        folder = self.mirror / spec["repo"] / spec["ref"] / spec["path"]
        write(folder / "SKILL.md", skill("playwright-cli"))
        for rel in spec["required"]:
            write(folder / rel, "reference")
        apply = ("--offline", self.mirror, "--apply")
        self.setup("--skill", old, *apply)
        path = self.project / "agents-lock.json"
        lock = json.loads(path.read_bytes())
        lock["skills"][old] = lock["skills"].pop(new)
        write(path, json.dumps(lock, indent=2) + "\n")
        self.assertEqual(self.command("check", self.project)["outdated"], [])
        self.assertEqual(self.setup("--skill", new, *apply)["reuse"], ["playwright-cli"])
        self.command("update", self.project, "--skill", new, *apply)
        self.assertEqual(json.loads(path.read_bytes()), lock)
        restored = self.work / "restored"
        self.command("restore", restored, "--from-lock", path, *apply)
        self.assertEqual(json.loads((restored / "agents-lock.json").read_bytes()), lock)
