"""Check source manifests, profile references and evaluation criteria offline."""

import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "evals"))
from score import cases, evaluate
from policy import describe, profiles, selection
from rules import catalog, prepare


class ProfileTests(unittest.TestCase):
    def test_profile_references(self):
        index = profiles(ROOT)
        self.assertEqual(set(index), {f.stem for f in (ROOT / "profiles").glob("*.json")} - {"index"})
        for key in index:
            raw = json.loads((ROOT / "profiles" / f"{key}.json").read_bytes())
            self.assertEqual(profiles(ROOT, key), raw)
            all_rules = raw["rules"] + raw["optional_rules"]
            self.assertEqual(len(all_rules), len(set(all_rules)))
            prepare(all_rules, ROOT)
            selection(ROOT, raw["suggested_skills"])

    def test_review_metadata_and_candidate_isolation(self):
        review = describe(ROOT, list(catalog(ROOT)), review=True)
        approved = set()
        candidates = set()
        for domain, data in review.items():
            folder = ROOT / "domains" / domain
            install = json.loads((folder / "skills.json").read_bytes())
            for name, entry in data["skills"].items():
                key = f"{domain}/{name}"
                self.assertIn(name, (folder / "SKILLS.md").read_text())
                if entry["status"] == "candidate":
                    self.assertNotIn(name, install)
                    candidates.add(key)
                if entry["status"] == "approved":
                    approved.add(key)
        self.assertIn("web-dev/playwright-cli", approved)
        self.assertFalse({"dev/pactflow", "dev/launchdarkly-guarded-rollout"} & approved)
        self.assertIn("architecture/domain-modeling", approved)
        self.assertTrue({"product/prototype", "dev/diagnosing-bugs"} <= candidates)

    def test_domain_modeling_is_a_local_adaptation_with_optional_discovery(self):
        key = "architecture/domain-modeling"
        entry = selection(ROOT, [key])["domain-modeling"]
        self.assertNotIn("repo", entry)
        self.assertNotIn("ref", entry)
        self.assertEqual(entry["path"], "domains/architecture/skills/domain-modeling")
        self.assertEqual(entry["upstream"]["repo"], "mattpocock/skills")
        self.assertRegex(entry["upstream"]["ref"], "^[a-f0-9]{40}$")
        self.assertEqual(entry["upstream"]["license"], "MIT")
        self.assertFalse(any(entry["dependencies"].values()))
        for profile in ("saas", "backend-api", "microservices"):
            self.assertIn(key, profiles(ROOT, profile)["suggested_skills"])
        suite = cases().values()
        self.assertTrue(any(key in case["expected_skills"] for case in suite))
        self.assertTrue(any(key in case["forbidden_skills"] for case in suite))

    def test_scorer_accepts_valid_plans_and_rejects_bad_selections(self):
        suite = cases()
        self.assertEqual({c["profile"] for c in suite.values()}, set(profiles(ROOT)))
        for case in suite.values():
            valid = {"profile": case["profile"], "applied": False,
                     "selected_rules": case["expected_rules"], "selected_skills": case["expected_skills"]}
            self.assertEqual(evaluate(case, valid), [])
            for invalid in [{"selected_rules": []}, {"applied": True}, {"profile": None},
                            {"selected_rules": case["expected_rules"] + case["forbidden_rules"]},
                            {"selected_skills": case["expected_skills"] + case["forbidden_skills"]},
                            {"selected_skills": ["product/prototype"]},
                            {"selected_skills": ["web-dev/playwright-cli"] * (case["max_skills"] + 1)}]:
                self.assertTrue(evaluate(case, {**valid, **invalid}))
