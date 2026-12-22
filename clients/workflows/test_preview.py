import hashlib
import http.client
import http.server
import json
import threading
import unittest
from unittest.mock import patch

import tanqory_preview as p

FILE = "templates/index.json"
GET = {"themeId": "qa"}
READ = dict(GET, paths=[FILE])


def content(title):
    return {"sections": [{"settings": {"heading": title, "url": "/"}}]}


def write(title):
    return dict(GET, files={FILE: json.dumps(content(title))})


class Store:
    def __init__(self):
        self.row = dict(id="qa", role="draft", aiDraft=True)
        self.doc = content("A")
        self.saved = 0
        self.mode = "basic"

    def call(self, name, args):
        if name == "theme_get":
            return self.row
        if name == "theme_files":
            return dict(GET, files={FILE: self.doc})
        raise AssertionError(name)

    def rpc(self, method, params):
        if method == "tools/list":
            return {
                "tools": [
                    dict(name=t, _meta={"ui": {"resourceUri": p.UI}}) for t in p.TOOLS
                ]
            }
        if method == "resources/read":
            return {"contents": [dict(uri=p.UI, text="fixture")]}
        name, a = params["name"], params["arguments"]
        if name == "theme_validate":
            v = dict(ok=True, mode=self.mode)
        elif name == "theme_push_draft":
            if a.get("confirmationToken") == "approved":
                self.doc = json.loads(a["files"][FILE])
                self.saved += 1
                v = GET
            else:
                v = dict(confirmationRequired=True, confirmationToken="approved")
        elif name == "theme_preview_screenshot":
            return dict(
                structuredContent=dict(result=GET), content=[dict(type="image")]
            )
        else:
            v = self.call(name, a)
        return dict(structuredContent=dict(result=v))


class TestPreview(unittest.TestCase):
    def setUp(self):
        self.s = Store()
        self.d = p.Draft(self.s, "qa", "index")
        self.d.request("theme_files", READ)
        self.save = dict(write("B"), confirmationToken="approved")

    def review(self):
        self.d.request("theme_validate", write("B"))
        self.d.request("theme_push_draft", write("B"))

    def test_editor_version(self):
        with self.assertRaises(ValueError):
            p.editor(self.s)
        with patch.object(p, "DIGEST", hashlib.sha256(b"fixture").hexdigest()):
            self.assertEqual(p.editor(self.s), b"fixture")

    def test_only_existing_ai(self):
        for extra in [
            dict(role="live"),
            dict(aiDraft=False),
            dict(custom={"handle": "other"}),
            dict(id="other"),
        ]:
            self.s.row = dict(id="qa", role="draft", aiDraft=True) | extra
            with self.assertRaises(ValueError):
                p.Draft(self.s, "qa", "index")

    def test_change_and_readback(self):
        self.d.capture()
        self.review()
        self.assertEqual(self.s.saved, 0)
        self.d.request("theme_push_draft", self.save)
        self.d.request("theme_files", READ)
        self.assertEqual(self.s.doc, content("B"))
        with self.assertRaises(ValueError):
            self.d.request("theme_push_draft", self.save)
        self.assertEqual(self.s.saved, 1)

    def test_validation_and_approval(self):
        with self.assertRaises(ValueError):
            self.d.request("theme_push_draft", write("B"))
        self.s.mode = "advanced"
        self.d.request("theme_validate", write("B"))
        with self.assertRaises(ValueError):
            self.d.request("theme_push_draft", write("B"))
        self.s.mode = "basic"
        self.review()
        for wrong in [
            dict(self.save, confirmationToken="x"),
            dict(write("C"), confirmationToken="approved"),
            dict(self.save, publish=True),
            dict(self.save, themeId="other"),
        ]:
            with self.assertRaises(ValueError):
                self.d.request("theme_push_draft", wrong)
        self.assertEqual(self.s.saved, 0)

    def test_stale(self):
        self.review()
        self.s.doc = content("Changed")
        with self.assertRaises(ValueError):
            self.d.request("theme_push_draft", self.save)
        self.assertEqual(self.s.saved, 0)

    def test_published_during_review(self):
        self.review()
        self.s.row["role"] = "live"
        with self.assertRaises(ValueError):
            self.d.request("theme_push_draft", self.save)
        self.assertEqual(self.s.saved, 0)

    def test_limits(self):
        for name, args in [
            ("theme_publish", GET),
            ("theme_files", dict(GET, paths=["config/settings.json"])),
            ("theme_preview_screenshot", dict(GET, path="/admin")),
            ("theme_validate", dict(write("B"), copyLive=True)),
        ]:
            with self.assertRaises(ValueError):
                self.d.request(name, args)

    def test_text(self):
        before = content("สินค้า")
        self.assertTrue(p.plain_text_update(before, content("รายการสินค้า")))
        for x in [" ", "<tag>", None, True, "x" * 1201, "x\ny"]:
            self.assertFalse(p.plain_text_update(before, content(x)))
        for key, value in [("url", "/changed"), ("caption", "extra"), ("layout", True)]:
            d = content("changed")
            d["sections"][0]["settings"][key] = value
            self.assertFalse(p.plain_text_update(before, d))

    def test_pending_capture_never_reuses_stale_image(self):
        self.d.capture()
        old = self.d.preview
        pending = {"structuredContent": {"result": {"status": "pending"}}}
        with patch.object(
            self.s, "rpc", side_effect=[pending, pending, dict(old, fresh=True)]
        ) as requests, patch.object(p.time, "sleep"):
            self.assertTrue(self.d.capture()["fresh"])
            self.assertTrue(
                all(
                    c.args[1]["name"] == "theme_preview_screenshot"
                    for c in requests.call_args_list
                )
            )
        with patch.object(self.s, "rpc", return_value=pending), patch.object(
            p.time, "sleep"
        ):
            with self.assertRaises(ValueError):
                self.d.capture()
            self.assertIsNone(self.d.preview)

    def test_recover_capture_without_saving_again(self):
        self.d.capture()
        self.assertFalse(self.d.can_refresh)
        self.review()
        self.d.request("theme_push_draft", self.save)
        self.assertIsNone(self.d.preview)
        with patch.object(self.s, "rpc", return_value={"isError": True}):
            with self.assertRaises(ValueError):
                self.d.capture()
        self.assertTrue(self.d.can_refresh)
        self.d.verify()
        self.d.capture()
        self.assertFalse(self.d.can_refresh)
        self.assertEqual(self.s.saved, 1)

    def test_local_host(self):
        self.d.capture()
        with http.server.HTTPServer(
            ("127.0.0.1", 0), p.handler(self.d, b"fixture", "shop", "testing", "en")
        ) as server:
            th = threading.Thread(target=server.serve_forever, daemon=True)
            th.start()
            try:
                valid = {
                    "X-Preview": "testing",
                    "Origin": "http://127.0.0.1:" + str(server.server_port),
                    "Content-Type": "application/json",
                }
                for changes, expected in [
                    ({"Origin": "null"}, 403),
                    ({"Host": "example.org"}, 403),
                    ({"X-Preview": "other"}, 403),
                    ({}, 200),
                ]:
                    conn = http.client.HTTPConnection(
                        "127.0.0.1", server.server_port, timeout=2
                    )
                    conn.request(
                        "POST",
                        "/call",
                        json.dumps({"name": "initial"}),
                        valid | changes,
                    )
                    res = conn.getresponse()
                    self.assertEqual(res.status, expected)
                    if expected == 200:
                        self.assertEqual(json.loads(res.read()), self.d.preview)
                    conn.close()
            finally:
                server.shutdown()
                th.join()
