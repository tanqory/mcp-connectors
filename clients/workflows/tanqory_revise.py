#!/usr/bin/env python3
"""Compare edited site content to an earlier hidden import. Save only with --apply."""
import argparse
import hashlib
import http.client
import os
import re
from pathlib import Path
import secrets

from tanqory_import import Store, existing, prompt, write
from tanqory_site import build, clean, dump, require, routes
from tanqory_workflows import decode

READ = "query($id: ID!) { page(id: $id) { id handle title body isPublished } }"


def receipt_path(path, store, owned):
    require(path.is_file() and path.stat().st_size <= 220000000, "Check project size")
    raw = path.read_bytes()
    key = hashlib.sha256(raw + str(owned).encode()).hexdigest()[:12]
    dest = path.parent / f"receipt-{store}-{key}.json"
    require(not dest.is_symlink(), "Check receipt path")
    return decode(raw), dest


def prepare(before, after, receipt, handle, owned):
    require(
        before["source"] == after["source"] == receipt["source"]
        and receipt["store"] == handle
        and routes(before) == routes(after)
        and before["images"] == after["images"]
        and before["navigation"] == after["navigation"],
        "Keep the same store, source, paths, navigation and image inventory",
    )
    ids = receipt["pages"]
    require(
        0 < len(ids) <= 5000
        and set(ids) == {p["handle"] for p in before["pages"]}
        and len(set(ids.values())) == len(ids)
        and all(isinstance(i, str) and i for i in ids.values()),
        "A complete import receipt with unique page IDs is required",
    )
    media = {}
    for project in (before, after):
        for page in project["pages"]:
            for block in page["blocks"]:
                if owned and block["tag"] == "img":
                    src = block["url"]
                    name = project["images"][src]
                    upload = receipt["uploads"][name]
                    require(upload["url"] and block["text"].strip(), "Image not ready")
                    media[src] = upload["url"]

    def contents(project):
        out = {}
        for row in build(project, media):
            a = row["arguments"]
            out[a["handle"]] = (a["title"].strip(), a["bodyHtml"])
        return out

    old, new = contents(before), contents(after)
    require(old.keys() == new.keys() == ids.keys(), "Page list changed")
    return [(h, ids[h], old[h], new[h]) for h in old if old[h] != new[h]]


def verify_page(row, handle, page_id):
    require(
        row
        and row["id"] == page_id
        and row["handle"] == handle
        and row["isPublished"] is False,
        "Missing, moved, or published page: " + handle,
    )


def same_content(current, expected):
    # The editor serializes quoted characters in text nodes literally. Preserve
    # the markup and attribute bytes so a changed link or image still conflicts.
    def text(match):
        chunk = match[0]
        if chunk.startswith("<"):
            return chunk
        return (
            chunk.replace("&#x27;", "'")
            .replace("&#39;", "'")
            .replace("&quot;", '"')
            .replace("&nbsp;", "\u00a0")
        )

    def canonical(body):
        return re.sub(r"<[^>]*>|[^<]+", text, body)

    return current[0] == expected[0] and (
        current[1] is None or canonical(current[1]) == canonical(expected[1])
    )


def read_page(store, handle, page_id, body=True):
    query = READ if body else READ.replace(" body ", " ")
    data = store.call(
        "admin_read_page", {"document": query, "variables": {"id": page_id}}
    )
    require(
        not data.get("truncated"),
        "Cannot verify the full page. Use the Admin editor for: " + handle,
    )
    row = data.get("data", data)["page"]
    verify_page(row, handle, page_id)
    if body:
        require(isinstance(row.get("body"), str), "Missing page body")
    return row["title"], row["body"] if body else None


def revise(store, receipt, changes, apply=False, confirm=prompt):
    require(store.handle == receipt["store"], "Wrong target store")
    inventory = existing(store)
    for handle, page_id in receipt["pages"].items():
        verify_page(inventory.get(handle), handle, page_id)
    pending = []
    for h, ident, base, edited in changes:
        current = read_page(store, h, ident, base[1] != edited[1])
        if same_content(current, edited):
            continue  # A previous run may have stopped after the write.
        require(same_content(current, base), "The store has other edits: " + h)
        pending.append((h, ident, base, edited))
        print("/pages/" + h, clean(ident))
        for field, a, b in zip(("title", "body"), base, edited):
            if a != b:
                print(field, "before:", clean(a), "\n     after:", clean(b))
    print("Store:", store.handle, "changed hidden pages:", len(pending))
    if not apply or not pending:
        return len(pending)
    require(
        confirm("Update these hidden drafts in " + store.handle, store.handle),
        "Target not approved",
    )
    for h, ident, base, edited in pending:
        args = {"id": ident}
        for key, a, b in zip(("title", "bodyHtml"), base, edited):
            if a != b:
                args[key] = b

        def approve(message, expected):
            if not confirm("/pages/" + h + " — " + message, expected):
                return False
            require(
                same_content(read_page(store, h, ident, "bodyHtml" in args), base),
                "Changed during approval: " + h,
            )
            return True

        reply = write(store, "update_page", args, approve)
        verify_page(reply.get("page"), h, ident)
        require(
            same_content(read_page(store, h, ident, "bodyHtml" in args), edited),
            "Readback mismatch: " + h,
        )
        print("Verified hidden draft /pages/" + h)
    return len(pending)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("original", type=Path)
    p.add_argument("edited", type=Path)
    p.add_argument("--store", required=True)
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument("--owned-images", action="store_true")
    g.add_argument("--text-only", action="store_true")
    p.add_argument("--apply", action="store_true", help="Ask before saving each edit")
    a = p.parse_args()
    try:
        require(re.fullmatch("[a-z0-9][a-z0-9-]{0,62}", a.store), "Invalid store")
        old, source = receipt_path(a.original, a.store, a.owned_images)
        new, dest = receipt_path(a.edited, a.store, a.owned_images)
        require(
            source.is_file() and source.stat().st_size < 32000000,
            "Use the original project, its receipt and the original media option",
        )
        receipt = decode(source.read_bytes())
        changes = prepare(old, new, receipt, a.store, a.owned_images)
        if dest.exists():
            require(
                dest.is_file()
                and dest.stat().st_size < 32000000
                and decode(dest.read_bytes()) == receipt,
                "Conflicting receipt",
            )
        store = Store(a.store, False, revise=True, apply=a.apply)
        revise(store, receipt, changes, a.apply)
        if a.apply:
            if not dest.exists():
                tmp = dest.with_suffix("." + secrets.token_hex(6) + ".tmp")
                with tmp.open("x", encoding="utf8") as f:
                    f.write(dump(receipt))
                try:
                    os.link(tmp, dest)
                finally:
                    tmp.unlink()
            print("Receipt for your next revision:", dest.name)
        else:
            print("Read-only comparison. Add --apply to review each save.")
    except (
        OSError,
        KeyError,
        TypeError,
        AttributeError,
        ValueError,
        EOFError,
        http.client.HTTPException,
        RecursionError,
        StopIteration,
    ) as exc:
        p.error(
            str(exc)
            if type(exc) is ValueError
            else "Stopped. Check the store and the original receipt before continuing."
        )


if __name__ == "__main__":
    main()
