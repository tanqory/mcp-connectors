#!/usr/bin/env python3
"""Rehearse a multi-location inventory import against raw admin exports, offline."""

import argparse
import csv
import hashlib
import io
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

LIMIT = 64 * 1024 * 1024
MAX = 2147483647
IDENTITY = {
    "sku",
    "variant id",
    "handle",
    "variant",
    "barcode",
    "title",
    "product",
    "bin name",
    "hs code",
    "coo",
    "variant barcode",
} | {f"option{i} {k}" for i in range(1, 4) for k in ("value", "name")}
NATIVE = {"available", "on hand", "committed", "unavailable", "incoming", "location"}
STATES = {
    "location",
    "on hand (current)",
    "on hand (new)",
    "available (not editable)",
    "committed (not editable)",
    "unavailable (not editable)",
    "incoming (not editable)",
}


def check(cond, reason):
    if not cond:
        raise ValueError(reason)


def norm(value):
    return re.sub(r"[\s_-]+", " ", value.strip().casefold())


def quantity(text, label):
    check(
        re.fullmatch(r"-?[0-9]{1,10}", text) and abs(int(text)) <= MAX,
        f"{label} requires a whole number in range",
    )
    return int(text)


def read(path, label, fingerprints):
    path = Path(path)
    check(
        path.is_file() and not path.is_symlink() and path.stat().st_size <= LIMIT,
        f"{label} requires a regular CSV under 64 MiB",
    )
    raw = path.read_bytes()
    fingerprints[label] = hashlib.sha256(raw).hexdigest()
    reader = csv.reader(io.StringIO(raw.decode("utf-8-sig"), newline=""), strict=True)
    header = [norm(x) for x in next(reader, [])]
    header = [
        {
            "url handle": "handle",
            "variant sku": "sku",
            "variant barcodes": "barcode",
        }.get(h, h)
        for h in header
    ]
    check(
        header and all(header) and len(set(header)) == len(header),
        f"{label} invalid or repeated header",
    )
    for cells in reader:
        if not cells:
            continue
        line = f"{label} line {reader.line_num}"
        check(
            len(cells) == len(header) and all("\0" not in c for c in cells),
            f"{line} invalid row",
        )

        def clean(x):
            x = x.strip()
            return x[1:] if re.match(r"^'[=+@-]", x) else x

        yield line, dict(zip(header, map(clean, cells)))


def options(row):
    named = [row.get(f"option{i} value", "") for i in range(1, 4)]
    named = [x for x in named if x]
    check(not any(" / " in x for x in named), "Ambiguous option separator")
    raw = " / ".join(named)
    value = row.get("variant", "")
    check(not raw or not value or raw == value, "Variant and option values disagree")
    value = raw or value
    return "" if value.casefold() == "default title" else value


def catalog(path, files):
    products = {}
    for line, r in read(path, "products", files):
        check(
            {"handle", "price", "sku"} <= r.keys() and r["handle"],
            f"{line} expected product export",
        )
        if (
            not r["price"]
            and not r["sku"]
            and not options(r)
            and not r.get("title")
            and r.get("product image url")
        ):
            continue
        check(re.fullmatch(r"[0-9]+(?:\.[0-9]+)?", r["price"]), f"{line} invalid price")
        key = r["handle"], options(r)
        check(key not in products, f"{line} repeated product options")
        products[key] = r
    check(products, "Empty catalog")
    return products


def load_stock(paths, products, files, label):
    stock = {}
    names = {}
    variants = {}
    keys = {}
    for index, path in enumerate(paths, 1):
        locations = set()
        for line, r in read(path, f"{label}{index}", files):
            check(
                {
                    "variant id",
                    "handle",
                    "variant",
                    "location",
                    "sku",
                    "available",
                    "on hand",
                    "committed",
                    "unavailable",
                }
                <= r.keys(),
                f"{line} expected location export",
            )
            loc = r["location"]
            check(
                loc
                and norm(loc)
                not in {
                    "all locations",
                    "ทุกตำแหน่ง",
                    "ทุกตำแหน่งที่ตั้ง",
                    "ทุกสาขา",
                    "ทุกที่ตั้ง",
                    "ที่ตั้งทั้งหมด",
                },
                f"{line} use individual location exports",
            )
            locations.add(loc)
            check(
                names.setdefault(norm(loc), loc) == loc,
                f"{line} location names collide",
            )
            uid = r["variant id"]
            check(
                re.fullmatch("[a-zA-Z0-9][a-zA-Z0-9-]{0,99}", uid),
                f"{line} invalid variant ID",
            )
            key = (r["handle"], options(r))
            check(
                key in products and products[key]["sku"] == r["sku"],
                f"{line} missing or inconsistent product identity",
            )
            check(
                variants.setdefault(uid, key) == key
                and keys.setdefault(key, uid) == uid,
                f"{line} conflicting variant mapping",
            )
            check((loc, uid) not in stock, f"{line} duplicate stock row")
            values = {
                k: quantity(r[k], line + " " + k)
                for k in ["available", "on hand", "committed", "unavailable"]
            }
            check(
                values["committed"] >= 0
                and values["unavailable"] >= 0
                and values["available"] + values["committed"] + values["unavailable"]
                == values["on hand"],
                f"{line} stock states do not balance",
            )
            stock[loc, uid] = dict(key=key, sku=r["sku"], source=line, **values)
        check(len(locations) == 1, f"{label}{index} supply one location per export")
    return stock, names


def resolve(row, indexes):
    candidates = []
    for field in ("variant id", "sku"):
        if row.get(field):
            candidates.append(indexes[field].get(row[field], set()))
    if row.get("handle"):
        variant = options(row)
        if variant:
            candidates.append(indexes["key"].get((row["handle"], variant), set()))
        else:
            candidates.append(indexes["handle"].get(row["handle"], set()))
    elif options(row):
        candidates.append(indexes["option"].get(options(row), set()))
    check(
        row.get("sku") or row.get("handle") or row.get("variant id"), "missing identity"
    )
    matches = set.intersection(*candidates)
    check(matches, "unknown or contradictory identifiers")
    check(
        len(matches) == 1, "ambiguous identity, supply variant ID or handle and options"
    )
    return next(iter(matches))


def rehearse(products, baseline, proposed, fresh=None):
    files = {}
    catalog_rows = catalog(products, files)
    old, names = load_stock(baseline, catalog_rows, files, "baseline")
    now, _ = load_stock(fresh, catalog_rows, files, "fresh") if fresh else (old, names)
    indexes = {
        field: defaultdict(set)
        for field in ["variant id", "sku", "key", "handle", "option"]
    }
    for (_, uid), v in old.items():
        handle, option = v["key"]
        for field, x in [
            ("variant id", uid),
            ("sku", v["sku"]),
            ("key", v["key"]),
            ("handle", handle),
            ("option", option),
        ]:
            if x:
                indexes[field][x].add(uid)
    events = []
    seen = set()

    def apply(line, row, uid, loc, kind, new, prior=""):
        check(loc in names.values(), "unknown location or spelling mismatch")
        key = loc, uid
        check(key in old and key in now, "variant missing at this location")
        check(key not in seen, "multiple changes for the same location and variant")
        seen.add(key)
        b, c = old[key], now[key]
        check(b["key"] == c["key"] and b["sku"] == c["sku"], "variant was reassigned")
        if prior:
            check(
                quantity(prior, "on hand (current)") == b["on hand"],
                "stale On hand (current)",
            )
        n = quantity(new, kind)
        check(c[kind] >= 0, "negative restore quantity requires separate review")
        check(n >= 0, "negative target requires separate review")
        if kind == "on hand":
            check(
                n >= c["committed"] + c["unavailable"],
                "on-hand target consumes reserved or unavailable stock",
            )
        else:
            check(
                n + c["committed"] + c["unavailable"] <= MAX,
                "projected on-hand outside range",
            )
        fields = ("on hand", "available", "committed", "unavailable")
        if c[kind] == n:
            status = "unchanged" if b[kind] == n else "already-applied"
        elif any(b[x] != c[x] for x in fields):
            status = "stale"
        else:
            status = "planned"
        events.append(
            dict(
                source=line,
                baseline=b["source"],
                observed=c["source"],
                location=loc,
                variantId=uid,
                sku=c["sku"],
                handle=c["key"][0],
                variant=c["key"][1],
                basis=kind,
                before=b[kind],
                current=c[kind],
                target=n,
                delta=n - c[kind],
                status=status,
            )
        )

    for line, r in read(proposed, "proposal", files):
        try:
            uid = resolve(r, indexes)
            if "on hand (current)" in r or "on hand (new)" in r:
                check(
                    "location" in r and not (r.keys() - IDENTITY - STATES),
                    "unexpected All states columns",
                )
                new = r.get("on hand (new)") or r.get("on hand (current)")
                apply(
                    line,
                    r,
                    uid,
                    r["location"],
                    "on hand",
                    new,
                    r.get("on hand (current)", ""),
                )
            elif {"available", "on hand"} & r.keys():
                check(
                    "location" in r and not (r.keys() - IDENTITY - NATIVE),
                    "unexpected location export columns",
                )
                loc = r["location"]
                b = old.get((loc, uid))
                check(b, "unknown location or variant")
                for k in ("committed", "unavailable"):
                    if r.get(k):
                        check(quantity(r[k], k) == b[k], f"{k} changed in input")
                fields = [k for k in ("on hand", "available") if r.get(k)]
                changed = [k for k in fields if quantity(r[k], k) != b[k]]
                check(fields and len(changed) <= 1, "use one quantity basis per change")
                kind = (changed or fields)[0]
                apply(line, r, uid, loc, kind, r[kind])
            else:
                columns = [k for k in r if k not in IDENTITY]
                check(
                    columns and all(k in names for k in columns),
                    "unrecognized matrix column",
                )
                for col in columns:
                    if r[col]:
                        apply(line, r, uid, names[col], "available", r[col])
        except ValueError as exc:
            events.append(dict(source=line, status="blocked", reason=str(exc)))
    check(events, "Empty change set")
    safe = not any(x["status"] in {"stale", "blocked"} for x in events)
    return dict(
        fingerprints=files,
        checkedFresh=bool(fresh),
        conflicts=not safe,
        safeToStage=safe and bool(fresh),
        events=events,
    )


def stage(report, directory):
    check(
        report["safeToStage"] and report["checkedFresh"],
        "staging requires fresh location exports and no blockers",
    )
    grouped = defaultdict(list)
    for r in report["events"]:
        if r["status"] == "planned":
            grouped[r["location"], r["basis"]].append(r)
    check(grouped, "no new changes to stage")
    folder = Path(directory)
    folder.mkdir(mode=0o700, exist_ok=False)
    mapping = []
    for i, ((loc, kind), rows) in enumerate(sorted(grouped.items()), 1):
        name = f"batch-{i:03d}"
        mapping.append(dict(batch=name, location=loc, basis=kind, rows=len(rows)))
        for suffix, field in [("forward", "target"), ("restore", "current")]:
            with (folder / f"{name}-{suffix}.csv").open(
                "x", encoding="utf-8-sig", newline=""
            ) as out:
                writer = csv.writer(out)
                writer.writerow(["Variant ID", kind.capitalize()])
                for row in rows:
                    writer.writerow([row["variantId"], row[field]])
    report["batches"] = mapping
    with (folder / "review.json").open("x", encoding="utf8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("products")
    parser.add_argument("proposal")
    parser.add_argument("--baseline", action="append", required=True)
    parser.add_argument("--fresh", action="append")
    parser.add_argument("--stage")
    args = parser.parse_args()
    try:
        check(not args.stage or args.fresh, "--stage requires --fresh per location")
        result = rehearse(args.products, args.baseline, args.proposal, args.fresh)
        if (
            args.stage
            and result["safeToStage"]
            and any(e["status"] == "planned" for e in result["events"])
        ):
            stage(result, args.stage)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0 if not result["conflicts"] else 1
    except (ValueError, UnicodeError, OSError, csv.Error) as err:
        print(json.dumps({"error": str(err)}), file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
