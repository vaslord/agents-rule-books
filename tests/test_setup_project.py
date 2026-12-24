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
