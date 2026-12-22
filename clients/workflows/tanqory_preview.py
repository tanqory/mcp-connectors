#!/usr/bin/env python3
"""Local browser host for the reviewed Tanqory Store draft editor."""
import argparse
import hashlib
import http.server
import json
import re
import secrets
import time
import webbrowser
from pathlib import Path

import tanqory_import as api
from tanqory_site import require

CLIENT = "Tanqory Draft Preview"
UI = "ui://tanqory-store/preview-v1.html"
DIGEST = "ea5ac638ca83fe90a5b2d7570d280d6889490115b3efd7e6ea2ba4adf5ecae7e"
PAGES = {"index": "/", "cart": "/cart", "search": "/search"}
TOOLS = {
    "theme_get",
    "theme_files",
    "theme_validate",
    "theme_push_draft",
    "theme_preview_screenshot",
}


def editor(store):
    tools = {x["name"]: x for x in store.rpc("tools/list", {})["tools"]}
    require(TOOLS <= tools.keys(), "Missing theme tools. Check your access.")
    require(
        tools["theme_preview_screenshot"]["_meta"]["ui"]["resourceUri"] == UI,
        "Missing editor.",
    )
    (data,) = store.rpc("resources/read", {"uri": UI})["contents"]
    page = data["text"].encode()
    require(
        data["uri"] == UI and hashlib.sha256(page).hexdigest() == DIGEST,
        "The editor version changed. Update the Tanqory preview helper before continuing.",
    )
    return page


class PreviewStore(api.Store):
    def __init__(self, handle):
        require(
            re.fullmatch(r"[a-z0-9][a-z0-9-]{0,62}", handle),
            "Use a single store handle.",
        )
        self.url = "https://mcp.tanqory.com/stores/" + handle
        self.index = 0
        self.allowed = TOOLS
        self.headers = {
            "Authorization": "Bearer "
            + api.authorize(self.url, "read_themes write_themes", client_name=CLIENT)
        }
        response = self.rpc(
            "initialize",
            dict(
                protocolVersion="2025-06-18",
                capabilities={
                    "extensions": {
                        "io.modelcontextprotocol/ui": {
                            "mimeTypes": ["text/html;profile=mcp-app"]
                        }
                    }
                },
                clientInfo=dict(name=CLIENT, version="1.0.0"),
            ),
        )
        self.headers["MCP-Protocol-Version"] = response["protocolVersion"]
        self.rpc("notifications/initialized", {})


def eligible(row):
    return (
        row.get("role") == "draft"
        and row.get("aiDraft") is True
        and not row.get("custom")
        and bool(re.fullmatch(r"[a-zA-Z0-9_-]{1,128}", row.get("id", "")))
    )


FIELDS = re.compile(
    r"heading|eyebrow|title|subtitle|subheading|subtext|text|buttonLabel|secondaryLabel|caption|label|description|announcement",
    re.I,
)


def content(raw):
    return json.loads(raw) if isinstance(raw, str) else raw


def stable(doc):
    return json.dumps(doc, sort_keys=True, allow_nan=False)


def plain_text_update(before, after):
    """Preserve the structure, blocks, links and settings outside editable strings."""
    if not isinstance(before, dict) or not isinstance(after, dict):
        return False

    def collect(document):
        copy = json.loads(stable(document))
        texts = []
        block_keys = []

        def visit(blocks, depth=0):
            if not isinstance(blocks, list) or depth > 5:
                return
            for block in blocks:
                if not isinstance(block, dict):
                    continue
                settings = block.get("settings")
                if isinstance(settings, dict):
                    text_fields = []
                    for k, v in settings.items():
                        if (
                            FIELDS.fullmatch(k)
                            and isinstance(v, str)
                            and v.strip()
                            and len(v) <= 1200
                            and not re.search(r"[<>\r\n]", v)
                        ):
                            texts.append(v)
                            text_fields.append(k)
                    for k in text_fields:
                        settings[k] = ""
                    block_keys.append(text_fields)
                visit(block.get("blocks"), depth + 1)

        visit(copy.get("sections"))
        return (stable(copy), block_keys), texts

    left, a = collect(before)
    right, b = collect(after)
    return left == right and len(a) == len(b) and a != b


class Draft:
    def __init__(self, store, theme, template):
        self.store, self.id = store, theme
        self.path = PAGES[template]
        self.file = f"templates/{template}.json"
        self.capture_args = dict(
            themeId=theme, path=self.path, viewports=["desktop", "mobile"]
        )
        self.validated = self.approved = self.preview = None
        self.can_refresh = False
        self.original = None
        self.verify()

    def verify(self):
        row = self.store.call("theme_get", {"themeId": self.id})
        require(
            row.get("id") == self.id and eligible(row),
            "Choose an existing AI draft, never a live or custom theme.",
        )

    def request(self, name, a):
        require(name in TOOLS and a.get("themeId") == self.id, "Unexpected target.")
        if name == "theme_get":
            require(set(a) == {"themeId"}, "Invalid theme read.")
        elif name == "theme_files":
            require(a == dict(themeId=self.id, paths=[self.file]), "Invalid file read.")
        elif name == "theme_preview_screenshot":
            require(a == self.capture_args, "Unexpected preview.")
        else:
            files = a["files"]
            require(
                set(files) == {self.file} and isinstance(files[self.file], str),
                "Invalid file.",
            )
            base = dict(themeId=self.id, files=files)
            if name == "theme_validate":
                self.approved = self.validated = None
                require(a == base, "Unexpected option.")
                require(
                    plain_text_update(self.original, content(files[self.file])),
                    "Only plain text changes are allowed.",
                )
            else:
                require(base == self.validated, "Validate these exact changes first.")
                if "confirmationToken" in a:
                    require(
                        self.approved
                        and a == dict(base, confirmationToken=self.approved),
                        "Review these changes first.",
                    )
                    self.approved = self.validated = None
                else:
                    require(a == base, "Invalid save option.")
                    self.approved = None
                self.verify()
                current = self.store.call(
                    "theme_files", dict(themeId=self.id, paths=[self.file])
                )
                require(
                    current.get("themeId") == self.id
                    and stable(content(current["files"][self.file]))
                    == stable(self.original),
                    "Draft changed. Reopen the preview.",
                )
        out = self.store.rpc("tools/call", dict(name=name, arguments=a))
        require(
            not out.get("isError"),
            "Request failed. Check your draft in Studio before retrying.",
        )
        res = out["structuredContent"]["result"]
        if name == "theme_files":
            require(res.get("themeId") == self.id, "Different theme.")
            doc = content(res["files"][self.file])
            if self.original is None:
                self.original = doc
            require(
                stable(self.original) == stable(doc),
                "Draft changed. Reopen the preview.",
            )
        if name == "theme_push_draft" and "confirmationToken" in a:
            require(
                res.get("themeId") == self.id and not res.get("confirmationRequired"),
                "Save unverified.",
            )
            self.original = content(a["files"][self.file])
            self.can_refresh = True
            self.preview = None
        if (
            name == "theme_validate"
            and res.get("ok") is True
            and res.get("mode") not in ("partner", "advanced")
        ):
            self.validated = base
        if name == "theme_push_draft" and "confirmationToken" not in a:
            require(
                res.get("confirmationRequired") is True
                and not res.get("approvalRequired")
                and isinstance(res.get("confirmationToken"), str),
                "Review unavailable.",
            )
            self.approved = res["confirmationToken"]
        if (
            name == "theme_preview_screenshot"
            and res.get("themeId") == self.id
            and any(i.get("type") == "image" for i in out.get("content", []))
        ):
            self.preview = out
            self.can_refresh = False
        return out

    def capture(self):
        self.preview = None
        for attempt in range(3):
            out = self.request("theme_preview_screenshot", self.capture_args)
            if self.preview:
                return self.preview
            if (
                out["structuredContent"]["result"].get("status") != "pending"
                or attempt == 2
            ):
                break
            time.sleep(4)
        raise ValueError(
            "Preview not ready. Check the store in Studio and retry later."
        )


def handler(draft, page, handle, key, locale):
    host_page = Path(__file__).with_name("preview-host.html").read_text(encoding="utf8")
    host_page = (
        host_page.replace("__STORE__", handle)
        .replace("__ID__", draft.id)
        .replace("__LANG__", locale)
        .encode()
    )

    class Host(http.server.BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def setup(self):
            super().setup()
            self.connection.settimeout(12)

        def matches(self):
            return self.headers.get("Host") == f"127.0.0.1:{self.server.server_port}"

        def answer(self, body, ctype="text/html; charset=utf-8", frame=False):
            self.send_response(200)
            self.send_header("Content-Type", ctype)
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Referrer-Policy", "no-referrer")
            policy = "default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; base-uri 'none'; form-action 'none'; "
            policy += (
                "sandbox allow-scripts; img-src data:; frame-ancestors 'self'"
                if frame
                else "frame-src 'self'; frame-ancestors 'none'; connect-src 'self'"
            )
            self.send_header("Content-Security-Policy", policy)
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            if self.matches():
                if self.path == "/":
                    return self.answer(host_page)
                if self.path == "/ui":
                    return self.answer(page, frame=True)
            self.send_error(404)

        def do_POST(self):
            if not (
                self.matches()
                and self.path == "/call"
                and self.headers.get("Origin") == "http://" + self.headers["Host"]
                and self.headers.get("Content-Type") == "application/json"
                and secrets.compare_digest(
                    self.headers.get("X-Preview", "").encode(), key.encode()
                )
            ):
                return self.send_error(403)
            try:
                size = int(self.headers["Content-Length"])
                require(0 < size <= 750000, "Unexpected size.")
                data = json.loads(self.rfile.read(size))
                if data == dict(name="initial"):
                    out = draft.preview
                elif data == dict(name="recapture"):
                    require(draft.can_refresh, "No saved draft to refresh.")
                    draft.verify()
                    out = draft.capture()
                elif data.get("name") == "theme_preview_screenshot":
                    require(
                        data.get("arguments") == draft.capture_args,
                        "Unexpected preview.",
                    )
                    out = draft.capture()
                else:
                    out = draft.request(data["name"], data["arguments"])
                self.answer(json.dumps(out).encode(), "application/json")
            except Exception:
                self.send_error(400)

    return Host


def run(handle, template, locale):
    store = PreviewStore(handle)
    page = editor(store)
    choices = [d for d in store.call("theme_get", {})["themes"] if eligible(d)]
    require(choices, "Create an AI draft with Tanqory Store first.")
    print("Store", handle, "·", template)
    for i, d in enumerate(choices, 1):
        print(i, json.dumps(d.get("name", ""), ensure_ascii=False), d["id"])
    choice = int(
        input("Choose a draft number to open, or press Enter to cancel: ").strip()
        or "0"
    )
    require(1 <= choice <= len(choices), "No draft selected.")
    draft = Draft(store, choices[choice - 1]["id"], template)
    draft.capture()
    key = secrets.token_urlsafe(32)
    with http.server.HTTPServer(
        ("127.0.0.1", 0), handler(draft, page, handle, key, locale)
    ) as server:
        server.timeout = 1
        require(
            webbrowser.open(f"http://127.0.0.1:{server.server_port}/#{key}"),
            "Open locally on a computer with a browser.",
        )
        print("Preview open. Press Ctrl+C to stop. Session closes after 12 minutes.")
        deadline = time.monotonic() + 720
        while time.monotonic() < deadline:
            server.handle_request()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--store", required=True)
    parser.add_argument("--template", choices=PAGES, default="index")
    parser.add_argument("--language", choices=["th", "en"], default="en")
    args = parser.parse_args()
    try:
        run(args.store, args.template, args.language)
    except (KeyboardInterrupt, EOFError):
        print("Closed.")
    except ValueError as e:
        raise SystemExit(
            str(e)[:160]
            if type(e) is ValueError
            else "Invalid data. Check the draft before retrying."
        ) from None
    except Exception:
        raise SystemExit(
            "Could not verify the service. Check Studio before retrying."
        ) from None
