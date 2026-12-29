"""Offline migration checks for two static builds and redirect rules."""
import argparse
import csv
from pathlib import Path
import io
import json
import os
import re
from collections import defaultdict
from html.parser import HTMLParser
from urllib.parse import quote, unquote, urljoin, urlsplit
from xml.etree import ElementTree as ET

from reconcile import load_snapshot, product_routes

ORIGIN = "https://offline.invalid"
MAX_PATHS = 30000


def require(ok, message):
    if not ok:
        raise ValueError(message)


def read(path, limit=4_000_000):
    require(path.is_file() and not path.is_symlink(), "Expected a regular file")
    with path.open("rb") as stream:
        data = stream.read(limit + 1)
    require(len(data) <= limit, "Input exceeds file size limit")
    return data.decode("utf-8-sig")


def path_only(value):
    require(value.startswith("/") and not value.startswith("//") and len(value) <= 2048,
            "Expected a root-relative URL")
    require(value.isprintable() and "\\" not in value and not re.search(r"%(?![0-9A-Fa-f]{2})", value),
            "Invalid URL path")
    require(not any(unquote(s).lower() in (".", "..") for s in value.split("/")), "Ambiguous dot segment")
    return quote(value, safe="/-._~!$&'()*+,;=:@%")


def local(href, base, origin):
    """Return a local path and decoded fragment without disclosing query strings."""
    require(href.isprintable() and "\\" not in href and len(href) <= 4096, "Invalid link")
    u = urlsplit(urljoin(origin + base, href))
    o = urlsplit(origin)
    if (u.scheme, u.netloc.lower()) != (o.scheme, o.netloc.lower()):
        return None
    return path_only(u.path or "/"), unquote(u.fragment, errors="strict")


class Page(HTMLParser):
    def __init__(self, text):
        super().__init__()
        self.links = []
        self.ids = set()
        self.keys = set()
        self.canonicals = []
        self.ld = None
        self.feed(text)
        self.close()
        require(self.ld is None, "Incomplete JSON-LD script")

    def handle_starttag(self, tag, attrs):
        a = {k: v or "" for k, v in attrs}
        if tag == "base" and "href" in a:
            raise ValueError("Resolve HTML base URLs before export")
        if a.get("id"):
            self.ids.add(a["id"])
        if tag == "a" and a.get("name"):
            self.ids.add(a["name"])
        if tag in ("a", "area") and a.get("href"):
            self.links.append((self.getpos()[0], a["href"]))
        if tag == "link" and "canonical" in a.get("rel", "").lower().split():
            self.canonicals.append(a.get("href", ""))
        if tag == "meta" and a.get("name") == "migration-id" and a.get("content"):
            self.keys.add(("page", a["content"]))
        if tag == "script" and a.get("type", "").lower() == "application/ld+json":
            self.ld = []

    def handle_data(self, data):
        if self.ld is not None:
            self.ld.append(data)

    def handle_endtag(self, tag):
        if tag != "script" or self.ld is None:
            return
        root = json.loads("".join(self.ld))
        self.ld = None
        queue = [root]
        while queue:
            item = queue.pop()
            if isinstance(item, list):
                queue.extend(item)
            elif isinstance(item, dict):
                if "@graph" in item:
                    queue.append(item["@graph"])
                if item.get("@type") == "Product" and isinstance(item.get("sku"), str) and item["sku"]:
                    self.keys.add(("sku", item["sku"]))


def build(root, literal):
    require(root.is_dir() and not root.is_symlink(), "Expected an unpacked build directory")
    pages = {}
    size = 0
    def stop(error):
        raise error
    for directory, dirs, files in os.walk(root, onerror=stop):
        folder = Path(directory)
        for entry in dirs:
            require(not (folder / entry).is_symlink(), "Linked build directory")
        for filename in files:
            if not filename.endswith(".html"):
                continue
            file = folder / filename
            size += file.lstat().st_size
            require(size <= 128_000_000 and len(pages) < MAX_PATHS, "Build too large")
            raw = "/" + file.relative_to(root).as_posix()
            require("?" not in raw and "#" not in raw, "Ambiguous HTML filename")
            if raw.endswith("/index.html"):
                raw = raw[:-10]
            elif not literal:
                raw = raw[:-5]
            path = path_only(raw)
            require(path not in pages, "Ambiguous build route")
            pages[path] = Page(read(file))
    require(pages, "Empty HTML build")
    return pages


class Rules(dict):
    """Exact paths first, then ordered trailing splats for known URLs."""

    def __init__(self, existing=None):
        super().__init__(existing or {})
        self.splats = list(existing.splats) if existing is not None else []

    def match(self, path):
        if path in self:
            return self[path]
        for prefix, target, anchor in self.splats:
            if path.startswith(prefix):
                suffix = path[len(prefix):]
                return path_only(target.replace(":splat", suffix)), anchor
        return None


def static_file(text, origin):
    result = Rules()
    for i, row in enumerate(text.splitlines(), 1):
        row = row.strip()
        if not row or row.startswith("#"):
            continue
        fields = row.split()
        require(len(row) <= 1000 and len(fields) in (2, 3), f"Invalid rule at line {i}")
        source, target = fields[:2]
        require(len(fields) == 2 or fields[2] in ("301", "302", "303", "307", "308"),
                f"Unsupported status at line {i}")
        require(source.startswith("/") and target.startswith("/") and
                not any(c in source + target for c in "?") and "#" not in source
                and ":" not in source and ":" not in target.replace(":splat", "")
                and "*" not in target and target.count(":splat") <= 1,
                f"Need local paths without queries or named parameters at line {i}")
        path = path_only(source)
        path_only(urlsplit(target).path)
        endpoint = local(target, "/", origin)
        require(endpoint is not None, "External destination")
        if "*" in path:
            require(path.endswith("/*") and path.count("*") == 1 and ":splat" not in endpoint[1],
                    "Only trailing /* with optional :splat in the destination path is supported")
            prefix = path[:-1]
            require(not any(prefix.startswith(p) for p, _, _ in result.splats), "Shadowed wildcard")
            result.splats.append((prefix, *endpoint))
        else:
            require(not result.splats and path not in result and ":splat" not in target,
                    "Use unique exact rules before wildcard rules")
            result[path] = endpoint
        require(len(result) <= 2000 and len(result.splats) <= 100, "Workers redirect count limit")
    return result


def rules(file, origin):
    result = Rules()
    if file is None:
        return result
    if file.name == "_redirects" or file.suffix == ".redirects":
        return static_file(read(file), origin)
    rows = csv.reader(io.StringIO(read(file)), strict=True)
    require(next(rows, None) == ["Redirect from", "Redirect to"], "Bad redirect CSV header")
    for pair in rows:
        if not pair:
            continue
        require(len(pair) == 2 and all(s.strip() and s.isprintable() for s in pair),
                f"Malformed redirect row {rows.line_num}")
        source, target = (s.strip() for s in pair)
        require(not any(c in source + target for c in "?*") and "#" not in source,
                "Use exact paths without queries or wildcards")
        paths = []
        for raw in [source, target]:
            require(not raw.startswith("//"), "Protocol-relative rule")
            if not urlsplit(raw).scheme:
                raw = "/" + raw.lstrip("/")
                path_only(urlsplit(raw).path)
            endpoint = local(raw, "/", origin)
            require(endpoint is not None, "Only same-origin rules can be proven offline")
            paths.append(endpoint)
        start = paths[0][0]
        require(start not in result, f"Duplicate route on row {rows.line_num}")
        require(start != paths[1][0], f"Self-redirect on row {rows.line_num}")
        result[start] = paths[1]
        require(len(result) <= MAX_PATHS, "Too many rules")
    return result


def trace(start, fragment, redirects):
    chain = [start]
    while True:
        match = redirects.match(chain[-1])
        if not match:
            break
        target, anchor = match
        fragment = anchor or fragment
        if target in chain:
            return chain + [target], fragment, "loop"
        chain.append(target)
        if len(chain) > 33:
            return chain, fragment, "hop_limit"
    return chain, fragment, None


def inspect_sites(before, after, proposed, *, existing=None, origin=ORIGIN, literal=False, catalog=None):
    o = urlsplit(origin)
    require(o.scheme in ("https", "http") and o.hostname and not o.username and
            origin == f"{o.scheme}://{o.netloc}" and o.netloc.isprintable(), "Supply only the site origin")
    old, new = build(before, literal), build(after, literal)
    base = rules(existing, origin)
    incoming = rules(proposed, origin)
    require(existing is None or not (base.splats or incoming.splats),
            "Overlay requires exact rules. Supply one combined file for wildcard checks")
    redirects = Rules(incoming)
    for path, endpoint in base.items():
        redirects.setdefault(path, endpoint)
    if catalog:
        for file in catalog:
            require(file.is_file() and not file.is_symlink() and file.stat().st_size <= 16_000_000,
                    "Invalid catalog input")
        for site, file in zip((old, new), catalog):
            for path, skus in product_routes(load_snapshot(file)).items():
                require(path in site, "Catalog product route missing from HTML export")
                site[path].keys.update(("sku", sku) for sku in skus)
    destinations = defaultdict(set)
    for url, page in new.items():
        for key in page.keys:
            destinations[key].add(url)

    tests = []
    proposals = {}
    def check(kind, source, start, fragment="", desired=None, line=0):
        require(len(tests) < 100000, "Too many checks")
        chain, anchor, error = trace(start, fragment, redirects)
        end = chain[-1]
        issues = []
        if error:
            issues.append(error)
        elif end not in new:
            issues.append("missing_page")
        elif anchor and anchor not in new[end].ids:
            issues.append("lost_anchor")
        if kind in ("legacy", "rule") and redirects.match(start) and start in new:
            issues.append("rule_masks_page")
        if kind == "canonical" and (start != source or len(chain) != 1 or fragment):
            issues.append("canonical_drift")
        if desired:
            if desired[0]:
                issues.append(desired[0])
            elif desired[1] != end:
                issues.append("wrong_identity")
        row = dict(kind=kind, source=source, line=line, chain=chain, issues=issues)
        if desired and desired[1]:
            row["expected"] = desired[1]
        if anchor:
            row["fragment"] = anchor
        tests.append(row)
        return row

    legacy_targets = {}
    for path, page in sorted(old.items()):
        desired = None
        if page.keys:
            targets = [destinations[key] for key in page.keys]
            if any(not values for values in targets):
                desired = ("identity_lost", None)
            elif any(len(values) != 1 for values in targets):
                desired = ("ambiguous_identity", None)
            elif len(set.union(*targets)) != 1:
                desired = ("split_identity", None)
            else:
                desired = (None, next(iter(targets[0])))
        legacy_targets[path] = desired
        result = check("legacy", path, path, desired=desired)
        target = result.get("expected")
        if target and path not in new and not redirects.match(path) and not redirects.match(target):
            proposals[path] = target

    masked = {p for p in new if redirects.match(p)}
    for path in sorted(set(redirects) | masked):
        row = check("rule", path, path)
        if path in base and path in incoming and base[path] != incoming[path]:
            row["issues"].append("replaces_existing_rule")
        if path in base:
            # A single changed intermediate edge can silently retarget many old URLs.
            previous, anchor, problem = trace(path, "", base)
            if not problem and (previous[-1], anchor) != (row["chain"][-1], row.get("fragment", "")):
                row["prior_terminal"] = previous[-1]
                if previous[-1] in old and old[previous[-1]].keys:
                    keys = old[previous[-1]].keys
                    if not keys.issubset(new[row["chain"][-1]].keys if row["chain"][-1] in new else set()):
                        row["issues"].append("inherited_identity_loss")
                else:
                    row["issues"].append("inherited_retarget")

    skipped = 0
    for site, kind in ((old, "bookmark"), (new, "link")):
        for path, page in sorted(site.items()):
            for line, href in page.links:
                ref = local(href, path, origin)
                if ref is None:
                    skipped += 1
                    continue
                target, anchor = ref
                if site is old and (not anchor or target not in old or anchor not in old[target].ids):
                    continue
                if site is new and any(target.lower().endswith(suffix) for suffix in
                                          (".pdf", ".jpg", ".png", ".zip", ".svg", ".webp", ".mp4")):
                    skipped += 1
                    continue
                item = check(kind, path, target, anchor, desired=legacy_targets.get(target) if site is old else None,
                             line=line)
                if site is old and target in proposals and anchor not in new[proposals[target]].ids:
                    proposals.pop(target, None)
            if site is new:
                for href in page.canonicals:
                    target = local(href, path, origin)
                    item = check("canonical", path, *(target or (path, "")))
                    if not href or not target or len(page.canonicals) != 1 or urlsplit(href).query:
                        item["issues"].append("invalid_canonical")
    bad_canonicals = {r["source"] for r in tests if r["issues"] and r["kind"] == "canonical"}
    proposals = {k: v for k, v in proposals.items() if v not in bad_canonicals}
    return dict(before=len(old), after=len(new), redirects=len(redirects), wildcards=len(redirects.splats), skipped=skipped,
                failed=sum(bool(row["issues"]) for row in tests), tests=tests, proposed_moves=proposals)


def draft(report):
    """Render unambiguous new rules only. Never replace a rule or an active page."""
    out = io.StringIO()
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(["Redirect from", "Redirect to"])
    writer.writerows(sorted(report["proposed_moves"].items()))
    return out.getvalue()


def junit(report):
    suite = ET.Element("testsuite", name="Site migration", tests=str(len(report["tests"])),
                       failures=str(report["failed"]))
    for i, row in enumerate(report["tests"]):
        label = f"{i} {row['source']}:{row['line']}"
        case = ET.SubElement(suite, "testcase", classname=row["kind"], name=label)
        if row["issues"]:
            failure = ET.SubElement(case, "failure", message=", ".join(row["issues"]))
            failure.text = json.dumps(row, sort_keys=True)
    return ET.tostring(suite, encoding="unicode")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("before", type=Path)
    parser.add_argument("after", type=Path)
    parser.add_argument("proposed", type=Path)
    parser.add_argument("--existing", type=Path)
    parser.add_argument("--origin", default=ORIGIN)
    parser.add_argument("--catalog", nargs=2, type=Path, metavar=("OLD_CSV", "NEW_CSV"))
    parser.add_argument("--literal", action="store_true", help="Keep .html on non-index pages")
    parser.add_argument("--format", choices=("json", "junit", "draft"), default="json")
    args = vars(parser.parse_args())
    output = args.pop("format")
    try:
        result = inspect_sites(**args)
    except (ValueError, OSError, csv.Error, RecursionError) as exc:
        print(json.dumps({"status": "invalid_input", "error": str(exc)[:180]}))
        return 2
    if output == "draft":
        print(draft(result), end="")
    else:
        print(junit(result) if output == "junit" else json.dumps(result, indent=2, sort_keys=True))
    return int(bool(result["failed"]))


if __name__ == "__main__":
    raise SystemExit(main())
