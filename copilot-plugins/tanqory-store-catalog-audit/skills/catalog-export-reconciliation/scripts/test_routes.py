"""Regression tests use only temporary directories and synthetic builds."""
import json
import tempfile
import unittest
from pathlib import Path
from xml.etree import ElementTree

from reconcile import compare, load_snapshot
from routes import draft, inspect_sites, junit


HEADER = "Redirect from,Redirect to\n"
CATALOG = "sku,location,product_handle,variant_id,price,currency,available\n"


class Migration(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.old = self.root / "before"
        self.new = self.root / "after"
        for path in (self.old, self.new):
            path.mkdir()
            self.page(path, "index", "<title>Home</title>")
        self.csv = self.root / "plan.csv"

    def page(self, folder, name, html):
        path = folder / (name + ".html")
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(html, encoding="utf-8")

    def run_plan(self, rows="", **kwargs):
        self.csv.write_text(HEADER + rows, encoding="utf-8")
        self.result = inspect_sites(self.old, self.new, self.csv, **kwargs)
        return [reason for t in self.result["tests"] for reason in t["issues"]]

    def test_published_docs_example(self):
        sample = Path(__file__).resolve().parents[1] / "examples/move"
        for plan, expected in [("broken", 4), ("fixed", 0)]:
            report = inspect_sites(sample / "before", sample / "after", sample / (plan + ".csv"),
                                   existing=sample / "existing.csv")
            self.assertEqual(report["failed"], expected)
            tree = ElementTree.fromstring(junit(report))
            self.assertEqual(len(tree.findall("testcase/failure")), expected)
            if expected:
                self.assertIn("inherited_identity_loss", json.dumps(report))

    def test_draft_round_trip_and_fragment(self):
        self.page(self.old, "index", '<a href="/old#setup">setup</a>')
        markup = '<meta content="docs" name="migration-id"><h1 id="setup">Setup</h1>'
        self.page(self.old, "old", markup)
        self.page(self.new, "new", markup)
        self.assertIn("missing_page", self.run_plan())
        plan = draft(self.result)
        self.assertEqual(plan, HEADER + "/old,/new\n")
        self.assertFalse(self.run_plan(plan[len(HEADER):]))
        self.page(self.new, "new", markup.replace("setup", "install"))
        self.assertIn("lost_anchor", self.run_plan("/old,/new\n"))
        self.run_plan()
        self.assertEqual(draft(self.result), HEADER)

    def test_wrong_product_even_when_page_exists(self):
        def product(sku):
            obj = {"@graph": [{"@type": "Product", "sku": sku}]}
            return '<script type="application/ld+json">' + json.dumps(obj) + '</script>'
        self.page(self.old, "tea", product("A"))
        self.page(self.new, "tea", product("B"))
        self.page(self.new, "green", product("A"))
        self.assertIn("wrong_identity", self.run_plan())
        self.assertFalse(self.result["proposed_moves"])
        self.assertIn("rule_masks_page", self.run_plan("/tea,/green\n"))

    def test_catalog_split_merge_and_reuse(self):
        files = [self.root / "a.csv", self.root / "b.csv"]
        for folder, file, handles in zip([self.old, self.new], files,
                                         [("a", "a", "b"), ("b", "c", "c")]):
            rows = []
            for i, handle in enumerate(handles):
                self.page(folder, "products/" + handle, "<title>Product</title>")
                rows.append(f"00{i},north,{handle},v{i},1.00,USD,4\n")
            file.write_text(CATALOG + "".join(rows), encoding="utf-8")
        reasons = self.run_plan(catalog=files)
        self.assertIn("split_identity", reasons)
        self.assertIn("wrong_identity", reasons)
        self.assertFalse(self.result["proposed_moves"])
        report = compare(*(load_snapshot(f) for f in files))
        flags = {code for row in report["product_lineage"] for code in row["flags"]}
        self.assertEqual(flags, {"split", "merge", "reused_path", "moved"})

    def test_existing_override(self):
        existing = self.root / "existing.csv"
        existing.write_text(HEADER + "/prior,/old\n/old,/\n", encoding="utf-8")
        self.page(self.new, "new", "New")
        reasons = self.run_plan("/old,/new\n", existing=existing)
        self.assertIn("replaces_existing_rule", reasons)
        self.assertEqual(reasons.count("inherited_retarget"), 2)

    def test_ambiguous_duplicate_identity(self):
        doc = '<meta name="migration-id" content="page">'
        self.page(self.old, "a", doc)
        for name in ["b", "c"]:
            self.page(self.new, name, doc)
        self.assertIn("ambiguous_identity", self.run_plan())
        self.assertFalse(self.result["proposed_moves"])

    def test_relative_and_absolute_links(self):
        self.page(self.new, "docs/index", '<a href="../home#go">Home</a><a href="https://other.invalid">out</a>')
        self.page(self.new, "home", '<h1 id="go"></h1>')
        self.page(self.new, "index", '<a href="https://test.invalid/docs/">Docs</a>')
        self.assertFalse(self.run_plan(origin="https://test.invalid"))
        self.assertEqual(self.result["skipped"], 1)

    def test_cycle_in_disconnected_rules(self):
        self.assertIn("loop", self.run_plan("/a,/b\n/b,/a\n"))

    def test_canonical_drift(self):
        self.page(self.new, "index", '<link href="/old" rel="canonical">')
        self.assertIn("canonical_drift", self.run_plan("/old,/\n"))

    def test_origin_rules_and_space_normalization(self):
        self.assertFalse(self.run_plan("https://test.invalid/old path,/\n", origin="https://test.invalid"))
        self.assertIn("/old%20path", [t["source"] for t in self.result["tests"]])

    def test_reject_ambiguous_csv(self):
        for plan in ["/a,/\na,/other\n", "/a,//example.com\n", "/a,/a\n", "/a,/b?token=1\n",
                     "/a,https://other.invalid/\n", "/../a,/\n", "/x/*,/\n"]:
            with self.subTest(plan=plan), self.assertRaises(ValueError):
                self.run_plan(plan)

    def test_symlink(self):
        (self.new / "escape.html").symlink_to(self.old / "index.html")
        with self.assertRaises(ValueError):
            self.run_plan()

    def test_untrusted_content(self):
        self.page(self.new, "index", '<script>throw 1</script><a href="/missing?token=private">open</a>')
        self.assertIn("missing_page", self.run_plan())
        self.assertNotIn("private", json.dumps(self.result))

    def test_exact_before_splat(self):
        self.page(self.old, "old/a", "A")
        self.page(self.old, "old/b", "B")
        self.page(self.new, "new/b", "B")
        rules = self.root / "_redirects"
        rules.write_text("# static\n/old/a / 301\n/old/* /new/:splat 302\n", encoding="utf8")
        result = inspect_sites(self.old, self.new, rules)
        self.assertEqual(result["failed"], 0)
        self.assertEqual(result["wildcards"], 1)
        self.assertIn(["/old/b", "/new/b"], [r["chain"] for r in result["tests"]])

    def test_shadowed_and_unprovable_rules(self):
        file = self.root / "preview.redirects"
        for text in ["/a/* /b\n/a/x /c", "/a/* /b\n/a/b/* /c", "/:locale/x /z", "/a /b 200"]:
            file.write_text(text, encoding="utf8")
            with self.assertRaises(ValueError):
                inspect_sites(self.old, self.new, file)

    def test_splat_hits_candidate(self):
        self.page(self.new, "v1/start", "<title>New</title>")
        file = self.root / "_redirects"
        file.write_text("/v1/* /", encoding="utf8")
        result = inspect_sites(self.old, self.new, file)
        self.assertEqual(result["failed"], 1)
        self.assertIn("rule_masks_page", result["tests"][-1]["issues"])

    def test_literal_export(self):
        self.page(self.new, "index", '<a href="/about.html">read</a>')
        self.page(self.new, "about", "About")
        self.assertFalse(self.run_plan(literal=True))


if __name__ == "__main__":
    unittest.main()
