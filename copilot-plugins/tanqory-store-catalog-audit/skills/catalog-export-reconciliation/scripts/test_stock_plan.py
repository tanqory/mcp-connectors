"""Offline regression cases. Uses only synthetic data."""
import csv
import tempfile
import unittest
from pathlib import Path

from stock_plan import rehearse, stage

EX = Path(__file__).resolve().parent.parent / "examples"
N, S = EX / "north.csv", EX / "south.csv"


class TestStockPlan(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.d = Path(scratch.name)
        self.base = [N, S]

    def plan(self, proposal="matrix.csv", fresh=None):
        return rehearse(
            EX / "products.csv", self.base, EX / proposal, fresh or self.base
        )

    def custom(self, text):
        f = self.d / "proposal.csv"
        f.write_text(text, encoding="utf-8-sig")
        return f

    def test_matrix(self):
        r = self.plan()
        self.assertTrue(r["safeToStage"])
        self.assertEqual([x["delta"] for x in r["events"]], [2, -3, 0, -4])
        self.assertEqual(r["events"][-1]["sku"], "")
        stage(r, self.d / "review")
        self.assertEqual(len(r["batches"]), 2)
        with (self.d / "review/batch-002-restore.csv").open(encoding="utf-8-sig") as f:
            self.assertEqual(
                [row[-1] for row in csv.reader(f)], ["Available", "12", "4"]
            )
        with self.assertRaises(FileExistsError):
            stage(r, self.d / "review")

    def test_conflict_blocks_entire_plan(self):
        r = self.plan(fresh=[EX / "north-after-order.csv", S])
        self.assertEqual(r["events"][0]["status"], "stale")
        with self.assertRaises(ValueError):
            stage(r, self.d / "fail")
        self.assertFalse((self.d / "fail").exists())

    def test_no_fresh_no_stage(self):
        r = rehearse(EX / "products.csv", self.base, EX / "matrix.csv")
        self.assertFalse(r["safeToStage"])
        with self.assertRaises(ValueError):
            stage(r, self.d / "batch")

    def test_on_hand(self):
        r = self.plan("counts.csv")
        self.assertTrue(r["safeToStage"])
        self.assertEqual([e["basis"] for e in r["events"]], ["on hand"] * 2)
        self.assertEqual([e["delta"] for e in r["events"]], [3, -1])

    def test_native(self):
        r = self.plan(self.custom(N.read_text().replace(",8,11,6", ",8,13,6")))
        self.assertTrue(r["safeToStage"])
        self.assertEqual(r["events"][0]["basis"], "on hand")

    def test_already_applied(self):
        updated = self.custom(N.read_text().replace(",8,11,6", ",10,13,6"))
        r = self.plan(fresh=[updated, S])
        self.assertEqual(r["events"][0]["status"], "already-applied")

    def test_bad_input(self):
        for text in ["SKU,North,North\nLT-S,2,3", "SKU,North\nLT-S,4,5"]:
            with self.assertRaises(ValueError):
                self.plan(self.custom(text))

    def test_blocks(self):
        for text in [
            "SKU,Location,On hand (new)\nLT-S,North,2",
            "SKU,Location,On hand (current),On hand (new)\nLT-S,North,12,14",
            "SKU,Location,Available,On hand\nLT-S,North,10,13",
            "SKU,Location,Available\nLT-S,North,-2",
            "Handle,North\nlinen,2",
            "SKU,North\nLT-S,3\nLT-S,3",
            "SKU,Handle,North\nLT-S,other,3",
            "SKU,North,Unknown\nLT-S,0,1",
            "SKU,North\nLT-S,1e10",
            "SKU,North\nLT-S,=1+2",
            "SKU,North\nunknown,1",
        ]:
            with self.subTest(input=text):
                self.assertTrue(self.plan(self.custom(text))["conflicts"])

    def test_unsafe_baseline(self):
        for old, new in [
            ("North", "All locations"),
            ("8,11,6", "9,11,6"),
            ("LT-S", "other"),
        ]:
            self.base = [self.custom(N.read_text().replace(old, new)), S]
            with self.assertRaises(ValueError):
                self.plan()


if __name__ == "__main__":
    unittest.main()
