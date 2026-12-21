import copy
import socket
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from tanqory_site import absolute, build, crawl, export, fetch, routes, sitemap
from tanqory_import import import_project, menu_plan

BASE = "https://example.org"
IMAGE = b"\x89PNG\r\n\x1a\nfixture"
HTML = "text/html"
PAGES = {
    "/robots.txt": (
        "text/plain",
        b"User-agent: *\nDisallow: /staff/\nSitemap: https://example.org/list.xml",
    ),
    "/list.xml": (
        "application/xml",
        b"<sitemapindex><sitemap><loc>/sub.xml</loc></sitemap></sitemapindex>",
    ),
    "/sub.xml": (
        "text/xml",
        b"<urlset><url><loc>/only-map</loc></url><url><loc>/</loc></url></urlset>",
    ),
    "/": (
        HTML,
        b'<html><head><title>Test</title></head><nav><a href="/about">About</a></nav><h1>Home</h1><p>Text</p><script>never()</script><a href="/go">See more</a><a href="/staff/list">No</a><a href="/account">Private</a><a href="https://other.example.org">Outside</a><img src="/pic.png" alt="Picture"><form>Hidden</form>',
    ),
    "/only-map": (HTML, b"<h1>Site map only</h1><p>Original</p>"),
    "/go": ("redirect", "/about"),
    "/about": (
        HTML,
        '<h1>เกี่ยวกับ</h1><p>เปิดทุกวัน</p><img src="/pic.png" alt="Picture"><a href="/">Home</a>'.encode(),
    ),
    "/pic.png": ("image/png", IMAGE),
}


class Store:
    handle = "test"

    def __init__(self):
        self.saved = []
        self.uploaded = 0
        self.calls = []

    def call(self, name, args):
        self.calls.append(name)
        if name == "get_shop":
            return {"name": "Test"}
        if name == "admin_read_pages":
            return {"pages": {"nodes": self.saved, "pageInfo": {"hasNextPage": False}}}
        if not args.get("confirmationToken"):
            return {
                "confirmationRequired": True,
                "confirmationToken": "fake",
                "summary": name,
            }
        if name == "theme_upload_asset":
            self.uploaded += 1
            return {"fileId": "fixture", "url": "https://cdn.example.org/new.png"}
        if name == "create_page":
            assert args["published"] is False
            row = dict(
                handle=args["handle"], id="p" + str(len(self.saved)), isPublished=False
            )
            self.saved.append(row)
            return {"page": row}
        raise AssertionError(name)


class SiteTest(unittest.TestCase):
    def setUp(self):
        self.fetched = []

        def reader(url, limit):
            self.assertTrue(url.startswith(BASE + "/"))
            path = url[len(BASE) :]
            self.fetched.append(path)
            mime, body = PAGES[path]
            return 302 if mime == "redirect" else 200, mime, body

        self.reader = reader
        self.project, self.assets = crawl(BASE, reader=reader, delay=0)
        self.store = Store()
        self.receipt = dict(store="test", source=BASE + "/", pages={}, uploads={})

    def test_links_sitemap_and_permissions(self):
        self.assertEqual(set(self.fetched), set(PAGES))
        self.assertEqual(len(self.fetched), len(PAGES))
        self.assertEqual(routes(self.project)[BASE + "/go"], "/pages/about")
        self.assertIn(
            'href="/pages/about"', build(self.project)[0]["arguments"]["bodyHtml"]
        )
        self.assertEqual(len(self.project["navigation"]), 1)
        self.assertEqual(self.project["issues"][0]["reason"], "robots")
        self.assertEqual(len(self.assets), 1)
        self.assertTrue(
            all(not x["arguments"]["published"] for x in build(self.project))
        )

    def test_limits_and_scope(self):
        p, _ = crawl(BASE, limit=1, reader=self.reader, delay=0)
        self.assertTrue(p["limitsReached"] and p["queued"])
        p, _ = crawl(BASE + "/about", reader=self.reader, delay=0, prefix=True)
        self.assertEqual(len(p["pages"]), 1)

    def test_private_and_dangerous_urls(self):
        for url in [
            "http://example.org/",
            "https://x:pass@example.org",
            "https://example.org/?secret=x",
            "/adm%69n/data",
            "/../checkout",
            "/sign-out",
            "/cart/add",
            "javascript:alert(1)",
            "https://example.org:8080/",
        ]:
            self.assertIsNone(absolute(BASE, url))
        with patch.object(
            socket,
            "getaddrinfo",
            return_value=[(None, None, None, None, ("127.0.0.1", 443))],
        ), patch.object(socket, "create_connection") as connect:
            with self.assertRaises(ValueError):
                fetch(BASE + "/", 1000)
            connect.assert_not_called()

    def test_xml(self):
        with self.assertRaises(ValueError):
            list(sitemap(b"<!DOCTYPE root><urlset/>"))

    def test_image_page_and_embedded_json(self):
        page = self.project["pages"][0]
        page["blocks"] = [{"tag": "img", "text": "", "url": BASE + "/logo.png"}]
        self.assertIn(page["title"], build(self.project)[0]["arguments"]["bodyHtml"])
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp) / "draft"
            export(self.project, self.assets, dest)
            view = (dest / "index.html").read_text()
            self.assertNotIn("PROJECT_DATA", view)
            self.assertIn('"tanqory-site-1"', view)

    def test_source_and_export(self):
        page = self.project["pages"][0]
        page["blocks"][0]["text"] = "</script><script>bad()</script>"
        body = build(self.project)[0]["arguments"]["bodyHtml"]
        self.assertNotIn("<script>", body)
        self.assertNotIn("never()", body)
        self.assertNotIn("Hidden", body)
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp) / "draft"
            export(self.project, self.assets, dest)
            self.assertNotIn("<script>bad()", (dest / "index.html").read_text())
            with self.assertRaises(FileExistsError):
                export(self.project, self.assets, dest)

    def run_import(self, base, approve=True):
        return import_project(
            self.project,
            base,
            self.store,
            True,
            self.receipt,
            lambda r: None,
            lambda s, word: approve or word == "test",
        )

    def test_menu_plan_uses_saved_pages_only(self):
        nav = self.project["navigation"]
        nav.extend(
            [
                nav[0],
                dict(menu="footer", title="Offsite", url="https://outside.example/"),
            ]
        )
        plan = menu_plan(self.project, {"about": "p1"})
        self.assertEqual(len(plan["proposed"]), 1)
        links = plan["proposed"][0]["arguments"]["links"]
        self.assertEqual(links, [dict(type="PAGE", title="About", resourceId="p1")])
        self.assertIn("https://outside.example/", plan["unresolved"])

    def test_import_resume(self):
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp) / "draft"
            export(self.project, self.assets, dest)
            self.assertEqual(self.run_import(dest), 3)
            self.assertEqual(self.run_import(dest), 3)
            self.assertEqual(self.store.uploaded, 1)
            self.assertEqual(len(self.store.saved), 3)
            self.assertNotIn("update_page", self.store.calls)
            self.store.saved[0]["isPublished"] = True
            with self.assertRaises(ValueError):
                self.run_import(dest)

    def test_no_approval_no_write(self):
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp) / "draft"
            export(self.project, self.assets, dest)
            with self.assertRaises(ValueError):
                self.run_import(dest, False)
            self.assertEqual((self.store.uploaded, self.store.saved), (0, []))

    def test_collisions_and_tampering(self):
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp) / "draft"
            export(self.project, self.assets, dest)
            self.store.saved = [{"handle": "about"}]
            with self.assertRaises(ValueError):
                self.run_import(dest)
            self.store.saved = []
            (dest / next(iter(self.assets))).write_bytes(b"x")
            with self.assertRaises(ValueError):
                self.run_import(dest)
            self.assertEqual(self.store.uploaded, 0)
            self.project["pages"][0]["blocks"][0]["tag"] = "script"
            with self.assertRaises(ValueError):
                build(self.project)

    def test_untrusted_input_cannot_publish(self):
        p = copy.deepcopy(self.project)
        p["pages"][0].update(published=True, tool="update_page", handle="../login")
        with self.assertRaises(ValueError):
            build(p)
        p["pages"][0]["handle"] = "ok"
        self.assertEqual(build(p)[0]["tool"], "create_page")
        self.assertFalse(build(p)[0]["arguments"]["published"])


if __name__ == "__main__":
    unittest.main()
