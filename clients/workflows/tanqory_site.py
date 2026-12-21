#!/usr/bin/env python3
"""Import an authorized public site into a private, editable Tanqory project."""
import argparse
import collections
import hashlib
import html
import http.client
import ipaddress
import json
import re
import socket
import ssl
import time
import unicodedata
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import quote, unquote, urljoin, urlsplit
from urllib.robotparser import RobotFileParser

from tanqory_workflows import require, HANDLE

AGENT = "TanqoryMigration"
FORMATS = {
    "image/jpeg": "jpg",
    "image/png": "png",
    "image/webp": "webp",
    "image/gif": "gif",
}
SKIP = {
    "script",
    "style",
    "template",
    "iframe",
    "noscript",
    "object",
    "svg",
    "canvas",
    "form",
    "button",
    "textarea",
    "select",
    "dialog",
    "audio",
    "video",
}
VOID = {
    "area",
    "base",
    "br",
    "col",
    "embed",
    "hr",
    "img",
    "input",
    "link",
    "meta",
    "param",
    "source",
    "track",
    "wbr",
}
BLOCKS = {
    "h1",
    "h2",
    "h3",
    "h4",
    "h5",
    "h6",
    "p",
    "li",
    "blockquote",
    "pre",
    "td",
    "th",
    "figcaption",
    "dt",
    "dd",
}
PRIVATE = re.compile(
    r"/(?:accounts?|auth|admin|logout|login|log-out|sign-?in|sign-?out|sign-?up|cart|checkouts?|orders?|payments?|reset|password|customers?|private|unsubscribe|api|wp-admin|delete|remove|add-to-cart)(?:[/.;]|$)",
    re.I,
)
EXCLUDE = re.compile(
    r"\.(?:zip|pdf|mp[34]|mov|webm|exe|docx?|xlsx?|md|json|css|js|woff2?|xml|svg|ico|webp|png|jpe?g|gif|avif|csv|gz)$",
    re.I,
)
MAX_BODY = 100000
MAX_SITE = 200 * 1024 * 1024
TEMPLATE = "tanqory-site-editor.html"


def absolute(base, value):
    if not isinstance(value, str) or not value.strip() or len(value) > 2048:
        return None
    try:
        url = urlsplit(urljoin(base, value.strip()))
        if (
            url.scheme != "https"
            or not url.hostname
            or "@" in url.netloc
            or url.port not in (None, 443)
            or url.query
        ):
            return None
        host = url.hostname.encode("idna").decode().lower()
        if (
            not re.fullmatch(r"[a-z0-9.-]+", host)
            or "." not in host
            or ".." in host
            or host.endswith(".")
        ):
            return None
        decoded = unquote(url.path or "/", errors="strict")
        if (
            any(ord(ch) < 32 or ch in "\\?#%" for ch in decoded)
            or ".." in decoded.split("/")
            or decoded.startswith("//")
            or PRIVATE.search(decoded)
        ):
            return None
        return "https://" + host + quote(decoded, safe="/-._~!$&'()*+,=:@")
    except (ValueError, UnicodeError):
        return None


def fetch(url, limit):
    """Fetch one canonical URL. Revalidate DNS on every hop and connect to a checked public IP."""
    require(absolute("", url) == url, "Invalid public address")
    u = urlsplit(url)
    host = u.hostname
    records = socket.getaddrinfo(host, 443, socket.AF_INET, socket.SOCK_STREAM)
    ips = [ipaddress.ip_address(r[4][0]) for r in records]
    require(
        ips
        and all(
            ip.is_global and not ip.is_multicast and not ip.is_reserved for ip in ips
        ),
        "Public origin required",
    )
    context = ssl.create_default_context()
    conn = http.client.HTTPSConnection(host, timeout=12, context=context)
    try:
        with socket.create_connection(records[0][4], timeout=12) as sock:
            conn.sock = context.wrap_socket(sock, server_hostname=host)
            conn.request(
                "GET",
                u.path,
                headers={"User-Agent": AGENT + "/1.3", "Accept-Encoding": "identity"},
            )
            res = conn.getresponse()
            if res.status in (301, 302, 303, 307, 308):
                return res.status, "redirect", res.getheader("Location") or ""
            if res.status != 200:
                return res.status, "", b""
            body = res.read(limit + 1)
            require(len(body) <= limit, "Resource exceeded size limit")
            return 200, res.headers.get_content_type(), body
    finally:
        conn.close()


def clean(value):
    return " ".join(
        "".join(c for c in str(value) if c.isprintable() or c.isspace()).split()
    )


class Page(HTMLParser):
    """Tokenize text rather than replaying remote markup or scripts."""

    def __init__(self, url):
        super().__init__()
        self.url = url
        self.title = self.description = ""
        self.tokens = []
        self.links = []
        self.images = []
        self.nav = []
        self.hide = []
        self.kind = "p"
        self.words = []
        self.anchor = None
        self.menu = []
        self.in_head = False
        self.dynamic = False
        self.canonical = None
        self.ignored_links = 0

    def flush(self):
        text = clean("".join(self.words))
        if text:
            if self.kind == "title":
                self.title = text[:255]
            elif self.anchor:
                dest, menu = self.anchor
                if menu:
                    self.nav.append(dict(title=text[:120], url=dest, menu=menu))
                else:
                    self.tokens.append(dict(tag="a", text=text, url=dest))
            elif not self.menu and not self.in_head:
                self.tokens.append(
                    dict(tag=self.kind if self.kind in BLOCKS else "p", text=text)
                )
        self.words = []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if self.hide or tag in SKIP or "hidden" in a or a.get("aria-hidden") == "true":
            if tag == "script":
                self.dynamic = True
            if tag not in VOID:
                self.hide.append(tag)
            return
        if tag == "head":
            self.in_head = True
        if tag == "body":
            self.in_head = False
        if tag == "meta" and (a.get("name") or "").lower() == "description":
            self.description = clean(a.get("content") or "")[:500]
        if tag == "link" and "canonical" in (a.get("rel") or "").split():
            self.canonical = absolute(self.url, a.get("href"))
        if tag in ("nav", "footer", "header"):
            self.flush()
            self.menu.append(tag)
        if (
            tag in BLOCKS
            or tag == "title"
            or tag in ("div", "section", "main", "article", "br", "hr", "ul", "ol")
        ):
            self.flush()
            self.kind = tag if tag in BLOCKS or tag == "title" else "p"
        if tag == "a":
            self.flush()
            dest = absolute(self.url, a.get("href"))
            if dest:
                self.links.append(dest)
                self.anchor = (
                    dest,
                    ("footer" if "footer" in self.menu else "main-menu")
                    if self.menu
                    else "",
                )
            else:
                self.ignored_links += 1
        if tag == "img" and not self.in_head:
            self.flush()
            source = absolute(self.url, a.get("data-src")) or absolute(
                self.url, a.get("src")
            )
            alt = clean(a.get("alt") or "")[:400]
            if source:
                self.images.append(source)
                if not self.menu:
                    self.tokens.append(dict(tag="img", url=source, text=alt))
            elif alt and not self.menu:
                self.tokens.append(dict(tag="p", text=alt))

    def handle_endtag(self, tag):
        if self.hide:
            if self.hide[-1] == tag:
                self.hide.pop()
            return
        if tag in BLOCKS or tag in (
            "head",
            "title",
            "nav",
            "footer",
            "header",
            "a",
            "div",
            "section",
            "main",
            "article",
            "ul",
            "ol",
        ):
            self.flush()
        if tag == "head":
            self.in_head = False
        if tag == "a":
            self.anchor = None
        if tag in self.menu:
            self.menu.remove(tag)
        if tag == self.kind:
            self.kind = "p"

    def handle_data(self, data):
        if not self.hide and (not self.in_head or self.kind == "title"):
            self.words.append(data)


def handle_for(url, used):
    path = unquote(urlsplit(url).path)
    ascii_path = unicodedata.normalize("NFKD", path).encode("ascii", "ignore").decode()
    stem = re.sub("[^a-z0-9]+", "-", ascii_path.lower()).strip("-")[:100] or (
        "home" if path == "/" else "page"
    )
    candidate = stem
    if stem in used or stem == "page":
        candidate = stem + "-" + hashlib.sha256(url.encode()).hexdigest()[:12]
    require(candidate not in used and HANDLE.fullmatch(candidate), "Handle collision")
    used.add(candidate)
    return candidate


def sitemap(raw):
    require(
        len(raw) <= 2_000_000 and b"<!" not in raw and b"\x00" not in raw,
        "Unsupported XML",
    )
    root = ET.fromstring(raw.decode("utf-8-sig"))
    tag = lambda el: el.tag.split("}")[-1]
    require(tag(root) in ("urlset", "sitemapindex"), "Invalid sitemap")
    for entry in root:
        if tag(entry) not in ("url", "sitemap"):
            continue
        for child in entry:
            if tag(child) == "loc" and child.text:
                yield tag(entry), child.text.strip()
                break


def image_ext(mime, blob):
    signatures = {
        "image/jpeg": b"\xff\xd8\xff",
        "image/png": b"\x89PNG\r\n\x1a\n",
        "image/gif": b"GIF8",
        "image/webp": b"RIFF",
    }
    require(
        mime in signatures
        and blob.startswith(signatures[mime])
        and (mime != "image/webp" or blob[8:12] == b"WEBP"),
        "Unsupported image",
    )
    return FORMATS[mime]


def crawl(start, limit=250, media=250, reader=fetch, delay=0.35, prefix=False):
    root = absolute("", start)
    require(
        root and 1 <= limit <= 5000 and 0 <= media <= 5000,
        "Use a public HTTPS URL, 1–5000 pages and 0–5000 images",
    )
    base = "https://" + urlsplit(root).netloc
    boundary = urlsplit(root).path.rstrip("/") if prefix else ""

    def allowed(url):
        if not url or not url.startswith(base + "/"):
            return False
        path = urlsplit(url).path
        return not boundary or path == boundary or path.startswith(boundary + "/")

    queue = collections.deque()
    seen = set()
    folders = collections.deque()
    maps = set()
    missing = []
    aliases = {}
    pages = []
    used = set()
    images = {}
    assets = {}
    nav = {}
    total = 0
    last = 0
    robots = RobotFileParser()

    def read(url, size):
        nonlocal last, total
        require(total < MAX_SITE, "Reached project size limit")
        wait = delay - (time.monotonic() - last)
        if wait > 0:
            time.sleep(wait)
        last = time.monotonic()
        status, mime, body = reader(url, min(size, MAX_SITE - total))
        total += len(body)
        return status, mime, body

    status, mime, body = read(base + "/robots.txt", 500000)
    require(status in (200, 404, 410), "Could not confirm robots policy")
    robots.parse(
        body.decode("utf-8-sig", errors="replace").splitlines() if status == 200 else []
    )
    delay = max(delay, robots.crawl_delay(AGENT) or 0)

    def enqueue(url):
        if (
            allowed(url)
            and url not in seen
            and not EXCLUDE.search(url)
            and len(seen) < 50000
        ):
            seen.add(url)
            queue.append(url)

    def add_map(url):
        if url and url.startswith(base + "/") and url not in maps and len(maps) < 20:
            maps.add(url)
            folders.append(url)

    enqueue(root)
    for entry in robots.site_maps() or [base + "/sitemap.xml"]:
        add_map(absolute(base + "/", entry))
    while folders:
        url = folders.popleft()
        if not robots.can_fetch(AGENT, url):
            continue
        try:
            status, mime, blob = read(url, 2000000)
            if status == 404:
                continue
            require(
                status == 200 and mime in ("text/xml", "application/xml", "text/plain"),
                "Sitemap unavailable",
            )
            for kind, raw in sitemap(blob):
                (add_map if kind == "sitemap" else enqueue)(absolute(url, raw))
        except (OSError, ValueError, ET.ParseError, http.client.HTTPException):
            missing.append(dict(url=url, reason="sitemap"))
    attempts = 0
    while queue and attempts < limit:
        url = queue.popleft()
        attempts += 1
        if not robots.can_fetch(AGENT, url):
            missing.append(dict(url=url, reason="robots"))
            continue
        try:
            status, mime, blob = read(url, 2000000)
            if mime == "redirect":
                target = absolute(url, blob)
                require(allowed(target) and target != url, "Redirect outside scope")
                aliases[url] = target
                enqueue(target)
                continue
            require(status == 200 and mime == "text/html", "Expected HTML")
            page = Page(url)
            page.feed(blob.decode("utf-8-sig"))
            page.close()
            page.flush()
            for link in page.links:
                enqueue(link)
            for item in page.nav:
                nav.setdefault((item["menu"], item["url"]), item)
            title = next(
                (x["text"] for x in page.tokens if x["tag"] == "h1"), page.title
            )
            require(title and page.tokens, "No usable title or content")
            if page.tokens[0]["tag"] == "h1" and len(page.tokens) > 1:
                page.tokens.pop(0)
            for img in page.images:
                images.setdefault(img, None)
            pages.append(
                dict(
                    source=url,
                    handle=handle_for(url, used),
                    title=title[:255],
                    description=page.description,
                    canonical=page.canonical,
                    blocks=page.tokens,
                    ignoredLinks=page.ignored_links,
                )
            )
        except (OSError, ValueError, http.client.HTTPException, RecursionError):
            missing.append(dict(url=url, reason="fetch-or-parse"))
    require(
        pages,
        "No importable pages. Check robots, URL, response or JavaScript-only content.",
    )
    count = 0
    for src in images:
        if (
            count >= media
            or not src.startswith(base + "/")
            or not robots.can_fetch(AGENT, src)
        ):
            continue
        count += 1
        try:
            status, mime, blob = read(src, 8000000)
            require(status == 200, "Image unavailable")
            ext = image_ext(mime, blob)
            name = "assets/" + hashlib.sha256(blob).hexdigest() + "." + ext
            assets[name] = blob
            images[src] = name
        except (ValueError, OSError, http.client.HTTPException):
            continue
    return (
        dict(
            format="tanqory-site-1",
            source=root,
            pages=pages,
            navigation=list(nav.values()),
            aliases=aliases,
            images=images,
            issues=missing,
            queued=list(queue),
            limitsReached=len(seen) >= 50000 or len(maps) >= 20 or bool(queue),
        ),
        assets,
    )


def routes(project):
    mapping = {}
    handles = set()
    for p in project["pages"]:
        h = p["handle"]
        require(
            HANDLE.fullmatch(h) and h not in handles and p["source"] not in mapping,
            "Check unique page handles and sources",
        )
        handles.add(h)
        mapping[p["source"]] = "/pages/" + h
    for start in project["aliases"]:
        url = start
        for _ in range(16):
            url = project["aliases"].get(url)
            if not url:
                break
            if url in mapping:
                mapping[start] = mapping[url]
                break
    return mapping


def build(project, media_urls=None):
    require(project["format"] == "tanqory-site-1", "Unsupported site project")
    mapping = routes(project)
    media_urls = media_urls or {}
    result = []
    esc = html.escape
    for page in project["pages"]:
        require(0 < len(page["title"].strip()) <= 255, "Invalid page title")
        lines = []
        for b in page["blocks"]:
            tag = b["tag"]
            text = esc(b["text"])
            if tag == "img":
                dest = media_urls.get(b["url"])
                if dest:
                    require(absolute("", dest) == dest, "Invalid uploaded image URL")
                    lines.append(f'<img src="{esc(dest)}" alt="{text}">')
                elif text:
                    lines.append(f"<p>{text}</p>")
            elif tag == "a":
                dest = mapping.get(b["url"])
                lines.append(
                    f'<p><a href="{esc(dest)}">{text}</a></p>'
                    if dest
                    else f"<p>{text}</p>"
                )
            else:
                require(tag in BLOCKS, "Unsupported block")
                tag = (
                    "p"
                    if tag in ("td", "th", "dt", "dd", "li", "figcaption")
                    else ("h2" if tag == "h1" else tag)
                )
                lines.append(f"<{tag}>{text}</{tag}>")
        if not lines and any(b["tag"] == "img" for b in page["blocks"]):
            lines.append("<p>" + esc(page["title"]) + "</p>")
        body = "\n".join(lines)
        require(
            0 < len(body.encode("utf-16-le")) // 2 <= MAX_BODY,
            "Page too large or empty. Split or add text before import.",
        )
        result.append(
            dict(
                tool="create_page",
                arguments=dict(
                    title=page["title"],
                    handle=page["handle"],
                    bodyHtml=body,
                    published=False,
                ),
            )
        )
    return result


def dump(obj):
    return json.dumps(obj, ensure_ascii=False, allow_nan=False, indent=2) + "\n"


def export(project, assets, path):
    plan = build(project)
    folder = Path(path)
    folder.mkdir(mode=0o700, parents=True, exist_ok=False)
    (folder / "assets").mkdir()
    for name, blob in assets.items():
        require(
            re.fullmatch(r"assets/[0-9a-f]{64}\.(?:jpg|webp|png|gif)", name),
            "Invalid asset name",
        )
        (folder / name).write_bytes(blob)
    (folder / "site.json").write_text(dump(project), encoding="utf8")
    (folder / "pages.json").write_text(dump(plan), encoding="utf8")
    (folder / "redirects.json").write_text(dump(routes(project)), encoding="utf8")
    template = Path(__file__).with_name(TEMPLATE).read_text(encoding="utf8")
    # Encode inert project data. Imported strings never become executable HTML.
    payload = (
        dump(project)
        .replace("&", "\\u0026")
        .replace("<", "\\u003c")
        .replace(">", "\\u003e")
    )
    (folder / "index.html").write_text(
        template.replace('"PROJECT_DATA"', payload, 1), encoding="utf8"
    )


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("url")
    p.add_argument("folder")
    p.add_argument(
        "--authorized",
        action="store_true",
        help="I may reuse the site content and images",
    )
    p.add_argument("--pages", type=int, default=250)
    p.add_argument("--images", type=int, default=250)
    p.add_argument(
        "--under-path",
        action="store_true",
        help="Keep page discovery below the starting path",
    )
    a = p.parse_args()
    try:
        require(a.authorized, "Confirm source permission with --authorized")
        require(not Path(a.folder).exists(), "Choose a new destination directory")
        project, assets = crawl(a.url, a.pages, a.images, prefix=a.under_path)
        export(project, assets, a.folder)
        print(
            "Pages:",
            len(project["pages"]),
            "Local media:",
            len(assets),
            "Issues:",
            len(project["issues"]),
            "Queued:",
            len(project["queued"]),
            "Unresolved images:",
            sum(not x for x in project["images"].values()),
        )
        print("Open index.html locally. Review every page before any store import.")
    except (ValueError, KeyError, OSError, http.client.HTTPException) as exc:
        p.error(
            str(exc)
            if type(exc) is ValueError
            else "Check source and destination. No store changed."
        )


if __name__ == "__main__":
    main()
