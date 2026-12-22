import contextlib
import copy
import io
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import tanqory_revise as rev
from tanqory_import import Store
from tanqory_site import build, dump


def page(h):
    return dict(
        source="https://example.org/" + h,
        handle=h,
        title=h,
        blocks=[dict(tag="p", text="Original")],
    )


class Sandbox:
    handle = "demo"

    def __init__(self, data):
        self.records = {}
        self.history = []
        for a in build(data):
            b = a["arguments"]
            i = "gid://tanqory/Page/" + b["handle"]
            self.records[i] = dict(
                id=i,
                handle=b["handle"],
                title=b["title"],
                body=b["bodyHtml"],
                isPublished=False,
            )

    def call(self, name, args):
        self.history.append(name)
        if name == "admin_read_pages":
            return {
                "pages": {
                    "nodes": list(self.records.values()),
                    "pageInfo": {"hasNextPage": False},
                }
            }
        if name == "admin_read_page":
            return {"data": {"page": self.records[args["variables"]["id"]]}}
        assert name == "update_page"
        assert set(args) <= {"id", "title", "bodyHtml", "confirmationToken"}
        if "confirmationToken" not in args:
            return dict(confirmationRequired=True, confirmationToken="fixture")
        assert args["confirmationToken"] == "fixture"
        p = self.records[args["id"]]
        p["title"] = args.get("title", p["title"])
        p["body"] = args.get("bodyHtml", p["body"])
        return {"page": p}


class Revision(unittest.TestCase):
    def setUp(self):
        self.original = dict(
            format="tanqory-site-1",
            source="https://example.org/",
            pages=[page("a"), page("b")],
            aliases={},
            navigation=[],
            images={},
        )
        self.edited = copy.deepcopy(self.original)
        self.edited["pages"][0]["title"] = "ติดต่อเรา"
        self.edited["pages"][1]["blocks"][0]["text"] = "Tea & cake"
        self.store = Sandbox(self.original)
        self.receipt = dict(
            store="demo",
            source=self.original["source"],
            pages={p["handle"]: i for i, p in self.store.records.items()},
            uploads={},
        )
        self.a, self.b = self.store.records.values()
        self.output = io.StringIO()
        out = contextlib.redirect_stdout(self.output)
        out.__enter__()
        self.addCleanup(out.__exit__, None, None, None)

    def prepare(self):
        return rev.prepare(self.original, self.edited, self.receipt, "demo", False)

    def apply(self, confirm=lambda *_: True):
        return rev.revise(self.store, self.receipt, self.prepare(), True, confirm)

    def test_compare_then_apply_and_replay(self):
        self.assertEqual(rev.revise(self.store, self.receipt, self.prepare()), 2)
        self.assertNotIn("update_page", self.store.history)
        self.assertEqual(self.apply(), 2)
        self.assertEqual(self.a["title"], "ติดต่อเรา")
        self.assertEqual(self.b["body"], "<p>Tea &amp; cake</p>")
        self.assertEqual(self.apply(), 0)
        self.assertEqual(self.store.history.count("update_page"), 4)

    def test_do_not_overwrite_or_publish(self):
        for key, bad in (
            ("body", "Changed"),
            ("isPublished", True),
            ("id", "other"),
            ("handle", "moved"),
        ):
            old = self.b[key]
            self.b[key] = bad
            with self.assertRaises(ValueError):
                self.apply()
            self.b[key] = old
        self.assertNotIn("update_page", self.store.history)

    def test_refusal_and_resume(self):
        with self.assertRaises(ValueError):
            self.apply(lambda msg, word: "/pages/b" not in msg)
        self.assertEqual(self.b["body"], "<p>Original</p>")
        self.assertEqual(self.apply(), 1)

    def test_change_while_approving(self):
        def concurrent(msg, word):
            if word == "SAVE":
                self.a["title"] = "Other"
            return True

        with self.assertRaises(ValueError):
            self.apply(concurrent)
        self.assertEqual(self.a["title"], "Other")
        self.assertEqual(self.store.history.count("update_page"), 1)

    def test_unchanged_body_is_never_rewritten(self):
        self.a["body"] = "<p>Separate admin edit</p>"
        self.apply()
        self.assertEqual(self.a["body"], "<p>Separate admin edit</p>")

    def test_serialization_preserves_literal_markup_and_urls(self):
        self.assertTrue(
            rev.same_content(("a", "<p>It's me</p>"), ("a", "<p>It&#x27;s me</p>"))
        )
        self.assertFalse(
            rev.same_content(("a", "<p>Hi</p>"), ("a", "&lt;p&gt;Hi&lt;/p&gt;"))
        )
        self.assertFalse(
            rev.same_content(("a", '<a href="/a">Go</a>'), ("a", '<a href="/b">Go</a>'))
        )

    def test_cut_body_stops_before_approval(self):
        with patch.object(self.store, "call", return_value={"truncated": True}):
            with self.assertRaisesRegex(ValueError, "full page"):
                rev.read_page(self.store, "a", "p")

    def test_foreign_receipt_or_new_routes(self):
        self.edited["pages"][0]["handle"] = "new"
        with self.assertRaises(ValueError):
            self.prepare()
        self.edited = copy.deepcopy(self.original)
        self.receipt["store"] = "foreign"
        with self.assertRaises(ValueError):
            self.prepare()

    def test_changed_image_caption_reuses_verified_upload(self):
        img = "https://example.org/shop.png"
        self.original["images"][img] = "shop.png"
        self.original["pages"][0]["blocks"].append(dict(tag="img", url=img, text="Old"))
        self.receipt["uploads"]["shop.png"] = dict(
            id="im", url="https://cdn.example.org/shop.png"
        )
        other = copy.deepcopy(self.original)
        other["pages"][0]["blocks"][-1]["text"] = "ร้านชา"
        changes = rev.prepare(self.original, other, self.receipt, "demo", True)
        self.assertIn(
            'src="https://cdn.example.org/shop.png" alt="ร้านชา"', changes[0][-1][1]
        )

    def test_compare_never_requests_write_grant(self):
        with patch(
            "tanqory_import.authorize", return_value="fixture"
        ) as auth, patch.object(
            Store,
            "rpc",
            side_effect=[
                {"protocolVersion": "test"},
                {},
                {"tools": [{"name": "admin_read_page"}, {"name": "admin_read_pages"}]},
            ],
        ):
            store = Store("demo", False, revise=True)
            auth.assert_called_once_with(
                "https://mcp.tanqory.com/stores/demo", "read_content"
            )
            with self.assertRaises(ValueError):
                store.call("update_page", {})

    def test_cli_keeps_original_receipt(self):
        with tempfile.TemporaryDirectory() as d:
            before = Path(d) / "old.json"
            after = Path(d) / "new.json"
            before.write_text(dump(self.original), encoding="utf8")
            after.write_text(dump(self.edited), encoding="utf8")
            old = rev.receipt_path(before, "demo", False)[1]
            old.write_text(dump(self.receipt), encoding="utf8")
            dest = rev.receipt_path(after, "demo", False)[1]
            with patch(
                "sys.argv",
                [
                    "revise",
                    str(before),
                    str(after),
                    "--store",
                    "demo",
                    "--text-only",
                    "--apply",
                ],
            ), patch.object(rev, "Store", return_value=self.store), patch(
                "builtins.input", side_effect=["demo", "SAVE", "SAVE"]
            ):
                rev.main()
            self.assertEqual(old.read_bytes(), dest.read_bytes())
            self.assertNotEqual(old, dest)
