#!/usr/bin/env python3
"""Import reviewed Tanqory site drafts into one chosen store. No overwrite or publication."""
import argparse
import base64
import hashlib
import http.client
import http.server
import json
import os
import re
import secrets
import time
import webbrowser
from pathlib import Path
from urllib.parse import urlsplit, urlencode, parse_qs

from tanqory_workflows import decode
from tanqory_site import routes
from tanqory_site import absolute, build, clean, dump, require, image_ext, FORMATS

AUTH = "https://api.tanqory.com/v1/oauth"
CLIENT = "Tanqory Site Import"
VERSION = "1.3.1"


def post(url, data, headers=None, form=False):
    u = urlsplit(url)
    require(
        u.scheme == "https" and u.netloc in ("api.tanqory.com", "mcp.tanqory.com"),
        "Unexpected service",
    )
    h = {
        "Content-Type": "application/x-www-form-urlencoded"
        if form
        else "application/json",
        "Accept": "application/json, text/event-stream",
        **(headers or {}),
    }
    body = urlencode(data) if form else json.dumps(data, ensure_ascii=False).encode()
    conn = http.client.HTTPSConnection(u.hostname, timeout=60)
    try:
        conn.request("POST", u.path, body, h)
        res = conn.getresponse()
        require(
            200 <= res.status < 300,
            "Service refused the request. Check permissions and store activity before retrying.",
        )
        if res.getheader("mcp-session-id") and headers is not None:
            headers["mcp-session-id"] = res.getheader("mcp-session-id")
        if res.status in (202, 204):
            return {}
        if res.headers.get_content_type() == "text/event-stream":
            for _ in range(128):
                line = res.readline(8000001)
                if not line:
                    break
                if line.startswith(b"data:") and line[5:].strip().startswith(b"{"):
                    return decode(line[5:])
            raise ValueError("No tool response received")
        return decode(res.read(8000000))
    finally:
        conn.close()


def authorize(endpoint, scopes, *, client_name=None):
    # Loopback-only public client. No redirect to an external callback and no tokens on disk.
    verifier = secrets.token_urlsafe(48)
    state = secrets.token_urlsafe(32)
    challenge = (
        base64.urlsafe_b64encode(hashlib.sha256(verifier.encode()).digest())
        .decode()
        .rstrip("=")
    )
    code = []

    class Callback(http.server.BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def do_GET(self):
            route = urlsplit(self.path)
            query = parse_qs(route.query)
            if (
                self.headers.get("Host") != host
                or route.path != "/callback"
                or query.get("state") != [state]
            ):
                return self.send_error(404)
            code.append(query.get("code", [""])[0])
            self.send_response(200)
            self.send_header("Cache-Control", "no-store")
            self.send_header("Content-Type", "text/plain; charset=utf-8")
            self.send_header("Referrer-Policy", "no-referrer")
            self.end_headers()
            self.wfile.write(b"Return to your Tanqory tool. You can close this tab.")

    with http.server.HTTPServer(("127.0.0.1", 0), Callback) as server:
        host = "127.0.0.1:" + str(server.server_port)
        callback = "http://" + host + "/callback"
        client = post(
            AUTH + "/register",
            dict(
                client_name=client_name or CLIENT,
                redirect_uris=[callback],
                grant_types=["authorization_code"],
                response_types=["code"],
                token_endpoint_auth_method="none",
                scope=scopes,
            ),
        )
        cid = client["client_id"]
        url = (
            AUTH
            + "/authorize?"
            + urlencode(
                dict(
                    response_type="code",
                    client_id=cid,
                    redirect_uri=callback,
                    scope=scopes,
                    resource=endpoint,
                    state=state,
                    code_challenge_method="S256",
                    code_challenge=challenge,
                )
            )
        )
        require(webbrowser.open(url), "Open this tool on a computer with a browser.")
        server.timeout = 1
        deadline = time.monotonic() + 300
        while not code and time.monotonic() < deadline:
            server.handle_request()
    require(code and code[0], "Authorization cancelled or timed out")
    payload = post(
        AUTH + "/token",
        dict(
            grant_type="authorization_code",
            client_id=cid,
            redirect_uri=callback,
            code=code[0],
            code_verifier=verifier,
            resource=endpoint,
        ),
        form=True,
    )
    require(
        set(payload.get("scope", scopes).split()) <= set(scopes.split()),
        "Unexpected permissions",
    )
    return payload["access_token"]


class Store:
    def __init__(self, handle, media, *, revise=False, apply=False):
        require(
            re.fullmatch(r"[a-z0-9][a-z0-9-]{0,62}", handle), "Use one store handle"
        )
        self.handle = handle
        self.url = "https://mcp.tanqory.com/stores/" + handle
        scopes = "read_products read_content write_content" + (
            " write_themes" if media else ""
        )
        self.allowed = {"get_shop", "admin_read_pages", "create_page"}
        if media:
            self.allowed.add("theme_upload_asset")
        if revise:
            scopes = "read_content" + (" write_content" if apply else "")
            self.allowed = {"admin_read_page", "admin_read_pages"}
            if apply:
                self.allowed.add("update_page")
        self.headers = {"Authorization": "Bearer " + authorize(self.url, scopes)}
        self.index = 0
        init = self.rpc(
            "initialize",
            dict(
                protocolVersion="2025-06-18",
                capabilities={},
                clientInfo=dict(name=CLIENT, version=VERSION),
            ),
        )
        self.headers["MCP-Protocol-Version"] = init["protocolVersion"]
        self.rpc("notifications/initialized", {})
        names = {x["name"] for x in self.rpc("tools/list", {})["tools"]}
        require(
            self.allowed <= names,
            "Missing tool or permission. Nothing imported.",
        )

    def rpc(self, method, params):
        self.index += 1
        req = dict(jsonrpc="2.0", method=method, params=params)
        if not method.startswith("notifications/"):
            req["id"] = self.index
        reply = post(self.url, req, self.headers)
        if "id" not in req:
            return {}
        require(
            reply.get("id") == self.index and "result" in reply,
            "No verified reply. Check the store before retrying.",
        )
        return reply["result"]

    def call(self, name, args):
        require(
            name in self.allowed,
            "Unexpected tool",
        )
        r = self.rpc("tools/call", dict(name=name, arguments=args))
        require(
            not r.get("isError"), name + " failed. Check the store before retrying."
        )
        return r["structuredContent"]["result"]


def existing(store):
    result = {}
    after = ""
    for _ in range(500):
        query = (
            "query { pages(first: 50"
            + after
            + ") { nodes { id handle isPublished } pageInfo { hasNextPage endCursor } } }"
        )
        answer = store.call("admin_read_pages", {"document": query})
        page = answer.get("data", answer)["pages"]
        for row in page["nodes"]:
            result[row["handle"]] = row
        info = page["pageInfo"]
        if not info["hasNextPage"]:
            return result
        require(info.get("endCursor"), "Missing page cursor")
        after = ", after: " + json.dumps(info["endCursor"])
    raise ValueError("Cannot verify every existing page")


def prompt(message, expected):
    print(clean(message))
    return (
        input("Type " + expected + " to proceed, or press Enter to stop: ").strip()
        == expected
    )


def write(store, name, args, confirm=prompt):
    ticket = store.call(name, args)
    require(
        ticket.get("confirmationRequired") is True
        and not ticket.get("approvalRequired")
        and isinstance(ticket.get("confirmationToken"), str)
        and ticket["confirmationToken"],
        "No ordinary approval received",
    )
    require(
        confirm(ticket.get("summary") or ticket.get("title") or name, "SAVE"),
        "Stopped before this change",
    )
    return store.call(name, {**args, "confirmationToken": ticket["confirmationToken"]})


def media_bytes(base, name):
    require(
        re.fullmatch(r"assets/[0-9a-f]{64}\.(?:jpg|webp|png|gif)", name),
        "Unexpected asset path",
    )
    path = base / name
    require(
        not path.is_symlink() and path.resolve().parent == base.resolve() / "assets",
        "Keep original asset paths",
    )
    with path.open("rb") as f:
        data = f.read(3 * 1024 * 1024 + 1)
    require(
        0 < len(data) <= 3 * 1024 * 1024
        and hashlib.sha256(data).hexdigest() == path.stem,
        "Missing, changed or oversized image",
    )
    mime = next(k for k, v in FORMATS.items() if name.endswith("." + v))
    image_ext(mime, data)
    return base64.b64encode(data).decode()


def menu_plan(project, saved):
    """Generate reviewable Store tool inputs. Hidden pages stay out of live menus."""
    paths = routes(project)
    menu = {"main-menu": [], "footer": []}
    seen = set()
    skipped = []
    for item in project.get("navigation", []):
        name = item["menu"]
        path = paths.get(item["url"])
        title = clean(item["title"])[:120]
        if name not in menu or not path or not title or path[7:] not in saved:
            skipped.append(item["url"])
            continue
        page_id = saved[path[7:]]
        if (name, page_id) in seen:
            continue
        seen.add((name, page_id))
        menu[name].append(dict(title=title, type="PAGE", resourceId=page_id))
    proposals = [
        dict(tool="add_menu_links", arguments=dict(menu=k, links=v[i : i + 20]))
        for k, v in menu.items()
        for i in range(0, len(v), 20)
    ]
    return dict(proposed=proposals, unresolved=skipped)


def import_project(project, base, store, owned, receipt, save, confirm=prompt):
    # Rebuild from a closed set of safe fields. Never execute a tool name or read a URL from an imported file.
    plan = build(project)
    require(plan and len(plan) <= 5000, "Invalid project size")
    shop = store.call("get_shop", {})
    names = existing(store)
    require(
        receipt["store"] == store.handle and receipt["source"] == project["source"],
        "Wrong import record",
    )
    for action in plan:
        h = action["arguments"]["handle"]
        old = receipt["pages"].get(h)
        if old:
            require(
                h in names
                and names[h]["id"] == old
                and names[h]["isPublished"] is False,
                "Previous page changed or missing",
            )
        else:
            require(
                h not in names, "Page already exists: " + h + ". Choose a new handle."
            )
    imgs = {}
    for p in project["pages"]:
        for b in p["blocks"]:
            if b["tag"] == "img":
                name = project["images"].get(b["url"])
                if owned:
                    require(
                        name
                        and not name.endswith(".gif")
                        and b["text"].strip()
                        and len(b["text"].encode("utf-16-le")) <= 1024,
                        "Use PNG, JPEG or WebP with 1–512 characters of alt text, or use --text-only",
                    )
                    media_bytes(base, name)
                    imgs[b["url"]] = (name, b["text"])
    require(
        confirm(
            f"Target {store.handle} ({shop['name']}). {len(plan)} pages, {len(imgs)} images. Hidden pages only.",
            store.handle,
        ),
        "Target not approved",
    )
    urls = {}
    for src, (name, alt) in imgs.items():
        if name not in receipt["uploads"]:
            data = media_bytes(base, name)
            print("Owned image:", name, clean(alt)[:120])
            r = write(
                store,
                "theme_upload_asset",
                dict(
                    source=dict(data=data, filename=Path(name).name),
                    alt=alt,
                    licence={"kind": "owned"},
                ),
                confirm,
            )
            require(
                r.get("fileId"),
                "Missing media identifier. Check files before retrying.",
            )
            receipt["uploads"][name] = {"id": r["fileId"], "url": r.get("url")}
            save(receipt)
        url = receipt["uploads"][name]["url"]
        require(
            url and absolute("", url) == url,
            "Upload still processing or URL not ready. Inspect the saved file record before continuing.",
        )
        urls[src] = url
    for action in build(project, urls):
        args = action["arguments"]
        handle = args["handle"]
        if handle in receipt["pages"]:
            continue
        print("/pages/" + handle, clean(args["title"]), clean(args["bodyHtml"])[:360])
        result = write(store, "create_page", args, confirm)
        page = result["page"]
        require(
            page["id"] and page["handle"] == handle and page["isPublished"] is False,
            "Unexpected page result. Inspect store before continuing.",
        )
        receipt["pages"][handle] = page["id"]
        save(receipt)
    current = existing(store)
    for handle, page_id in receipt["pages"].items():
        require(
            current[handle]["id"] == page_id
            and current[handle]["isPublished"] is False,
            "Readback failed",
        )
    receipt["menuPlan"] = menu_plan(project, receipt["pages"])
    save(receipt)
    return len(receipt["pages"])


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("project", type=Path)
    p.add_argument("--store", required=True, help="Tanqory store handle")
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument(
        "--owned-images",
        action="store_true",
        help="I own the rights to every included image",
    )
    g.add_argument(
        "--text-only", action="store_true", help="Use alt text in place of images"
    )
    a = p.parse_args()
    try:
        require(re.fullmatch("[a-z0-9][a-z0-9-]{0,62}", a.store), "Invalid handle")
        require(a.project.stat().st_size <= 220000000, "Project too large")
        raw = a.project.read_bytes()
        project = decode(raw)
        build(project)
        key = hashlib.sha256(raw + str(a.owned_images).encode()).hexdigest()
        target = a.project.parent / ("receipt-" + a.store + "-" + key[:12] + ".json")
        require(not target.is_symlink(), "Invalid receipt path")
        receipt = (
            decode(target.read_bytes())
            if target.exists()
            else dict(store=a.store, source=project["source"], uploads={}, pages={})
        )

        def save(out):
            tmp = target.with_suffix("." + secrets.token_hex(5) + ".tmp")
            with tmp.open("x", encoding="utf8") as f:
                f.write(dump(out))
            os.replace(tmp, target)

        print(
            "Connecting one store. Sign out of Tanqory Site Import from account security when done."
        )
        store = Store(a.store, a.owned_images)
        print(
            "Verified hidden pages:",
            import_project(
                project, a.project.parent, store, a.owned_images, receipt, save
            ),
        )
    except (
        OSError,
        TypeError,
        KeyError,
        ValueError,
        AttributeError,
        http.client.HTTPException,
        EOFError,
        StopIteration,
        RecursionError,
    ) as exc:
        p.error(
            str(exc)
            if type(exc) is ValueError
            else "Stopped. Check the store and local receipt before retrying."
        )


if __name__ == "__main__":
    main()
