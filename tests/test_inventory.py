import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).parents[1]
SPEC = importlib.util.spec_from_file_location("inventory", REPO / "skills/plugin-skill-advisor/scripts/inventory.py")
inventory = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(inventory)
SKILL = "---\nname: demo\ndescription: Test skill\n---\nBody\n"

class InventoryTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)

    def write(self, relative, text):
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return path

    def test_config_invalid_shape_does_not_crash_or_leak(self):
        config = self.write("config.toml", '[mcp_servers]\nbad = "SECRET_SENTINEL"\n[mcp_servers.good]\nenabled = true\n[plugins.p]\nenabled = "PRIVATE_VALUE"\n')
        result = inventory.collect([self.root], config)
        self.assertEqual(result["configured_mcp"], [{"name": "good", "enabled": True, "connection": "unverified"}])
        self.assertEqual(result["configured_plugins"], [{"name": "p", "enabled": "unspecified"}])
        self.assertNotIn("SECRET_SENTINEL", json.dumps(result))
        self.assertNotIn("PRIVATE_VALUE", json.dumps(result))
        self.assertTrue(result["errors"])

    def test_oversized_skill_is_skipped_and_reported(self):
        self.write("huge/SKILL.md", SKILL + "x" * (1024 * 1024))
        result = inventory.collect([self.root])
        self.assertEqual(result["skill_files"], 0)
        self.assertTrue(result["errors"])

    def test_missing_roots_are_counted_in_coverage(self):
        result = inventory.collect([self.root / "missing"])
        self.assertEqual(result["coverage"][0]["skill_files"], 0)
        self.assertTrue(result["errors"])

    def test_duplicate_paths_not_counted_twice(self):
        a = self.write("one/SKILL.md", SKILL)
        self.write("two/SKILL.md", SKILL)
        result = inventory.collect([self.root, a.parent])
        self.assertEqual(result["skill_files"], 2)
        self.assertEqual(len(result["exact_duplicate_groups"]), 1)
        self.assertEqual(len(result["exact_duplicate_groups"][0]), 2)
        self.assertTrue(all(row["readiness"] == "unverified" for row in result["skills"]))

    def test_invalid_enabled_never_becomes_secret(self):
        config = self.write("config.toml", '[mcp_servers.demo]\nenabled="NOT_A_BOOLEAN"\n[plugins.demo]\nenabled=false\n')
        result = inventory.collect([self.root], config)
        self.assertEqual(result["configured_mcp"][0]["enabled"], "unspecified")
        self.assertEqual(result["configured_plugins"][0]["enabled"], False)
        self.assertNotIn("NOT_A_BOOLEAN", json.dumps(result))

    def test_symlink_root_is_not_scanned(self):
        actual = self.root / "actual"
        self.write("actual/SKILL.md", SKILL)
        link = self.root / "link"
        try:
            link.symlink_to(actual, target_is_directory=True)
        except OSError:
            self.skipTest("Creating symlinks is unavailable with current OS permissions")
        report = inventory.collect([link])
        self.assertEqual(report["skill_files"], 0)
        self.assertTrue(report["errors"])

class CatalogTests(unittest.TestCase):
    def test_agent_catalog_distinguishes_claude_and_antigravity(self):
        catalog = json.loads((REPO / "catalog/advisor.json").read_text(encoding="utf-8-sig"))
        by_id = {route["id"]: route for route in catalog["tools"]}
        for route_id in ("claude-code", "antigravity-remote"):
            self.assertIn(route_id, by_id)
            self.assertTrue(by_id[route_id]["source"].startswith("https://"))
            self.assertTrue(by_id[route_id]["requirements"])
            self.assertNotIn("featureCostUsd", by_id[route_id])

if __name__ == "__main__":
    unittest.main()
