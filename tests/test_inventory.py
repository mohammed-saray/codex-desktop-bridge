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

    def test_empty_frontmatter_key_does_not_capture_next_line(self):
        path = self.write("odd/SKILL.md", "---\nname:\ndescription: Real description\n---\nBody\n")
        row = inventory.metadata(path)
        self.assertNotIn("name", row)
        self.assertEqual(row["description"], "Real description")
        self.assertEqual(row["metadata_status"], "needs-inspection")

    def test_metadata_fields_are_bounded(self):
        path = self.write("long/SKILL.md", "---\nname: " + "n" * 5000 + "\ndescription: " + "d" * 5000 + "\n---\n")
        row = inventory.metadata(path)
        self.assertLess(len(row["name"]), 300)
        self.assertLess(len(row["description"]), 1100)

    def test_config_entries_are_bounded(self):
        body = "".join("[plugins.p%d]\nenabled = true\n" % i for i in range(inventory.MAX_CONFIG_ENTRIES + 5))
        result = inventory.collect([self.root], self.write("config.toml", body))
        self.assertEqual(len(result["configured_plugins"]), inventory.MAX_CONFIG_ENTRIES)
        self.assertTrue(any(e["error"] == "config-entries-over-limit" for e in result["errors"]))

    def test_malformed_toml_reports_type_only(self):
        config = self.write("config.toml", '[mcp_servers.x\ntoken = "SECRET_SENTINEL"\n')
        result = inventory.collect([self.root], config)
        self.assertNotIn("SECRET_SENTINEL", json.dumps(result))
        self.assertTrue(result["errors"])

    def test_parent_dir_components_are_rejected(self):
        self.write("a/SKILL.md", SKILL)
        result = inventory.collect([self.root / "a" / ".." / "a"])
        self.assertEqual(result["skill_files"], 0)
        self.assertTrue(result["errors"])

    def test_linked_ancestor_root_is_not_scanned(self):
        self.write("actual/sub/SKILL.md", SKILL)
        link = self.root / "link"
        try:
            link.symlink_to(self.root / "actual", target_is_directory=True)
        except OSError:
            self.skipTest("Creating symlinks is unavailable with current OS permissions")
        result = inventory.collect([link / "sub"])
        self.assertEqual(result["skill_files"], 0)
        self.assertTrue(result["errors"])

    def test_existing_markdown_does_not_leave_partial_json(self):
        out = self.root / "already"
        self.write("already/inventory.md", "keep")
        data = inventory.collect([self.root])
        with self.assertRaises(FileExistsError):
            inventory.write_reports(data, out)
        self.assertFalse((out / "inventory.json").exists())
        self.assertEqual((out / "inventory.md").read_text(encoding="utf-8"), "keep")

    def test_reports_refuse_existing_and_dangling_link_targets(self):
        data = inventory.collect([self.root])
        out = self.root / "out"
        inventory.write_reports(data, out)
        with self.assertRaises(FileExistsError):
            inventory.write_reports(data, out)
        other = self.root / "out2"
        other.mkdir()
        outside = self.root / "outside.json"
        try:
            (other / "inventory.json").symlink_to(outside)
        except OSError:
            self.skipTest("Creating symlinks is unavailable with current OS permissions")
        with self.assertRaises(FileExistsError):
            inventory.write_reports(data, other)
        self.assertFalse(outside.exists())

    def test_reports_refuse_linked_output_directory(self):
        real = self.root / "real"
        real.mkdir()
        link = self.root / "linkout"
        try:
            link.symlink_to(real, target_is_directory=True)
        except OSError:
            self.skipTest("Creating symlinks is unavailable with current OS permissions")
        with self.assertRaises(OSError):
            inventory.write_reports(inventory.collect([self.root]), link / "new")
        self.assertEqual(list(real.iterdir()), [])

class CatalogTests(unittest.TestCase):
    def test_route_dates_are_iso_strings(self):
        catalog = json.loads((REPO / "catalog/advisor.json").read_text(encoding="utf-8-sig"))
        for route in catalog["tools"]:
            self.assertRegex(route.get("sourceReviewedOn", catalog["sourceReviewedOn"]), r"^\d{4}-\d{2}-\d{2}$")

    def test_web_launches_are_plain_https(self):
        catalog = json.loads((REPO / "catalog/advisor.json").read_text(encoding="utf-8-sig"))
        for route in catalog["tools"]:
            if route["launch"]["kind"] == "web":
                url = route["launch"]["url"]
                self.assertTrue(url.startswith("https://") and "@" not in url, route["id"])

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
