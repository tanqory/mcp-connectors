"""Exercise upgrades with synthetic Tanqory documents. No live store required."""
import json
import shutil
import tempfile
import unittest
from pathlib import Path

from theme_upgrade import read, rehearse


class Upgrade(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name) / "upgrade"
        shutil.copytree(Path(__file__).resolve().parents[1] / "examples/upgrade", self.root)
        self.saved = self.root / "saved"
        self.candidate = self.root / "candidate"
        self.target = self.candidate / "theme.manifest.json"
        self.mapping = self.root / "renames.json"
        self.group = self.saved / "groups/header.json"

    def change(self, path, edit):
        obj = read(path)
        edit(obj)
        path.write_text(json.dumps(obj), encoding="utf-8")

    def report(self):
        return rehearse(self.saved, self.candidate, self.mapping)

    def test_control(self):
        self.assertEqual(rehearse(self.saved, self.saved)["status"], "no_regressions_found")

    def test_shared_group_counts_reference_but_skips_override_and_hidden_inline(self):
        self.change(self.saved / "templates/cart.json", lambda d: d["sections"].extend(read(self.group)["sections"]))
        result = rehearse(self.saved, self.candidate)
        losses = [f for f in result["findings"] if f["reason"] == "field_removed"]
        self.assertEqual(len(losses), 1)
        self.assertEqual(losses[0]["pages"], ["index", "product.bundle"])
        self.assertEqual(losses[0]["id"], "top")

    def test_dry_run_deduplicates_moves_and_omits_values(self):
        original = self.group.read_bytes()
        result = self.report()
        self.assertEqual(self.group.read_bytes(), original)
        self.assertNotIn("Sample announcement", json.dumps(result))
        self.assertEqual(result["moves"], {"groups/header.json": [
            {"op": "move", "from": "/sections/0/settings/notice", "path": "/sections/0/settings/message"}]})

    def test_page_route_supplies_missing_parent_context_only_on_product(self):
        result = self.report()
        self.assertEqual(len(result["findings"]), 5)
        missing = [f for f in result["findings"] if f["reason"] == "missing_context:product"]
        self.assertEqual([f["pages"] for f in missing], [["index"]])
        self.assertEqual([f["reason"] for f in result["findings"]].count("choice_retired"), 2)
        self.assertEqual([f["reason"] for f in result["findings"]].count("app_slot_removed"), 2)

    def test_merchant_value_collision_prevents_move(self):
        self.change(self.group, lambda d: d["sections"][0]["settings"].update(message="keep"))
        self.assertEqual(self.report()["moves"], {})
        self.assertIn("rename_collision", {f["reason"] for f in self.report()["findings"]})

    def test_only_moves_require_review(self):
        def restore(d):
            d["sections"][1:] = read(self.saved / "theme.manifest.json")["sections"][1:]
        self.change(self.target, restore)
        self.assertEqual(self.report()["status"], "review_moves")

    def test_global_type_change_and_template_rules(self):
        def narrow(d):
            d["settingsSchema"][0]["items"][0]["type"] = "text"
            d["sections"][1]["placement"] = {"templates": ["product"]}
        self.change(self.target, narrow)
        findings = {f["reason"]: f["pages"] for f in self.report()["findings"]}
        self.assertEqual(findings["field_type_changed"], ["cart", "index", "product.bundle"])
        self.assertEqual(findings["template_excluded"], ["index"])

    def test_reject_cross_theme_comparison(self):
        self.change(self.target, lambda d: d["theme"].update(name="different"))
        with self.assertRaises(ValueError):
            self.report()

    def test_unresolved_group_is_inconclusive(self):
        self.change(self.saved / "templates/index.json", lambda d: d["groups"].update(header="../outside"))
        with self.assertRaises(ValueError):
            self.report()

    def test_duplicate_id_on_resolved_page(self):
        self.change(self.group, lambda d: d["sections"][0].update(id="amount"))
        with self.assertRaises(ValueError):
            self.report()

    def test_reject_symlink(self):
        (self.saved / "templates/link.json").symlink_to(self.group)
        with self.assertRaises(ValueError):
            self.report()

    def test_reject_duplicate_json_keys(self):
        self.mapping.write_text('{"header": {}, "header": {}}', encoding="utf-8")
        with self.assertRaises(ValueError):
            self.report()


if __name__ == "__main__":
    unittest.main()
