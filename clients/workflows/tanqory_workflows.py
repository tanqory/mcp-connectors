#!/usr/bin/env python3
"""Build reviewable Tanqory MCP inputs from merchant files. Never calls a write tool."""
import argparse
import csv
import html
import http.client
import ipaddress
import json
import re
import socket
import ssl
import sys
from decimal import Decimal, InvalidOperation
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit

MAX_BYTES = 2_000_000
HANDLE = re.compile(r'[a-z0-9][a-z0-9-]{0,254}')
THEME_PATH = re.compile(r'config/settings\.json|(?:groups|templates)/[a-zA-Z0-9][a-zA-Z0-9._-]*\.json')
THEME_ID = re.compile(r'[A-Za-z0-9][A-Za-z0-9._-]{0,127}')


def require(test, message):
    if not test:
        raise ValueError(message)


def decode(raw):
    def distinct(items):
        data = dict(items)
        require(len(data) == len(items), 'Duplicate JSON keys')
        return data
    obj = json.loads(raw, object_pairs_hook=distinct)
    json.dumps(obj, allow_nan=False)
    return obj


def read(path):
    with Path(path).open('rb') as f:
        data = f.read(MAX_BYTES + 1)
    require(len(data) <= MAX_BYTES, 'Input exceeds 2 MB')
    return data.decode('utf-8-sig')


def plan(path, currency, language):
    require(re.fullmatch('[A-Z]{3}', currency), 'Expected a three-letter currency')
    rows = csv.DictReader(read(path).splitlines())
    require(rows.fieldnames == ['title', 'handle', 'sku', 'price', 'quantity'], 'Use the supplied CSV header')
    products, handles, skus = [], set(), set()
    for line, row in enumerate(rows, 2):
        require(None not in row and all(row.values()), f'Missing or extra fields on row {line}')
        title, handle, sku, price, quantity = (v.strip() for v in row.values())
        require(0 < len(title) <= 255 and 0 < len(sku) <= 255, f'Invalid title or SKU on row {line}')
        require(HANDLE.fullmatch(handle), f'Invalid handle on row {line}')
        require(handle not in handles and sku.casefold() not in skus, f'Duplicate handle or SKU on row {line}')
        require(re.fullmatch(r'(0|[1-9][0-9]{0,7})(\.[0-9]{1,2})?', price) and Decimal(price) > 0, f'Invalid price on row {line}')
        require(re.fullmatch('[0-9]{1,7}', quantity) and 0 < int(quantity) <= 1_000_000, f'Invalid stock on row {line}')
        handles.add(handle)
        skus.add(sku.casefold())
        products.append(dict(title=title, handle=handle, variants=[dict(sku=sku, price=price, quantity=int(quantity))]))
    require(1 <= len(products) <= 25, 'Expected 1 to 25 single-variant products')
    args = dict(currency=currency, products=products)
    if language:
        require(re.fullmatch('[a-z]{2}', language), 'Use a two-letter language')
        args['language'] = language
    return dict(tool='build_store', arguments=args, review=[
        'Match store, currency, existing handles and SKUs before creation.',
        'Add verified media, shipping, destinations and any required settings before approval.'
    ])


class Source(HTMLParser):
    """Extract only plain text from selected semantic elements. Never copy executable markup."""
    tags = {'h1', 'h2', 'h3', 'p', 'li', 'title'}
    skip = {'script', 'style', 'nav', 'footer', 'iframe', 'noscript', 'template', 'form', 'svg', 'object', 'textarea', 'button', 'select', 'headless'}
    void = {'br', 'img', 'input', 'meta', 'link', 'hr', 'source', 'wbr', 'area', 'base', 'col', 'embed', 'param', 'track'}

    def __init__(self):
        super().__init__()
        self.ignored, self.items, self.words = [], [], []
        self.tag = None
        self.images = self.alt_missing = self.links = 0
        self.description = ''

    def flush(self):
        value = ' '.join(''.join(self.words).split())
        if self.tag and value:
            self.items.append((self.tag, value))
        self.words = []
        self.tag = None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        hidden = 'hidden' in a or a.get('aria-hidden') == 'true'
        if self.ignored or tag in self.skip or hidden:
            if tag not in self.void:
                self.ignored.append(tag)
            return
        if tag in self.tags:
            self.flush()
            self.tag = tag
        elif tag == 'br':
            self.words.append(' ')
        elif tag == 'img':
            self.images += 1
            self.alt_missing += 'alt' not in a
        elif tag == 'a' and a.get('href'):
            self.links += 1
        elif tag == 'meta' and a.get('name') == 'description':
            self.description = (a.get('content') or '').strip()

    def handle_endtag(self, tag):
        if self.ignored:
            if tag == self.ignored[-1]:
                self.ignored.pop()
        elif tag == self.tag:
            self.flush()

    def handle_data(self, data):
        if not self.ignored and self.tag:
            self.words.append(data)


def public_html(source):
    """One public HTTPS document only. Pin the checked IP, retain TLS hostname checks, never redirect."""
    require(not any(ord(c) < 33 for c in source), 'Invalid address')
    url = urlsplit(source)
    require(url.scheme == 'https' and url.hostname and not url.username and not url.password and
            '@' not in url.netloc and url.port in (443, None) and not url.query and not url.fragment,
            'Use one clean public HTTPS URL with no query or fragment')
    host = url.hostname.encode('idna').decode('ascii')
    require(re.fullmatch(r'[a-zA-Z0-9.-]+', host) and '.' in host and '..' not in host, 'Invalid domain')
    records = socket.getaddrinfo(host, 443, socket.AF_INET, socket.SOCK_STREAM)
    require(records and all(ipaddress.ip_address(r[4][0]).is_global and
                            not ipaddress.ip_address(r[4][0]).is_multicast for r in records), 'Public origins only')
    conn = http.client.HTTPSConnection(host, timeout=10, context=ssl.create_default_context())
    try:
        with socket.create_connection(records[0][4], timeout=10) as raw:
            conn.sock = ssl.create_default_context().wrap_socket(raw, server_hostname=host)
            conn.request('GET', url.path or '/', headers={'Accept': 'text/html', 'User-Agent': 'TanqoryMigration/1.2'})
            res = conn.getresponse()
            require(res.status == 200 and res.headers.get_content_type() == 'text/html',
                    'Use the final public HTML URL or a saved UTF-8 export')
            body = res.read(MAX_BYTES + 1)
            require(len(body) <= MAX_BYTES, 'Page exceeds 2 MB')
            return body.decode('utf-8-sig')
    finally:
        conn.close()


def migrate(source, handle, authorized):
    require(authorized, 'Confirm that you may reuse this source with --authorized')
    require(HANDLE.fullmatch(handle), 'Invalid destination handle')
    text = public_html(source) if '://' in source else read(source)
    page = Source()
    page.feed(text)
    page.close()
    page.flush()
    titles = [v for t, v in page.items if t == 'title']
    headings = [v for t, v in page.items if t == 'h1']
    title = (headings or titles or [''])[0]
    require(0 < len(title) <= 255, 'No usable title or H1')
    blocks = []
    omitted = False
    for tag, value in page.items:
        if tag == 'title':
            continue
        if tag == 'h1' and not omitted:
            omitted = True
            continue
        tag = {'li': 'p', 'h1': 'h2'}.get(tag, tag)
        blocks.append(f'<{tag}>{html.escape(value)}</{tag}>')
    body = '\n'.join(blocks)
    require(0 < len(body) <= 100000, 'No usable page content or body too large')
    return dict(tool='create_page', arguments=dict(title=title, handle=handle, bodyHtml=body, published=False),
                audit=dict(titleCount=len(titles), headingCount=len(headings), descriptionPresent=bool(page.description),
                           imagesToReview=page.images, missingAlt=page.alt_missing, linksToRebuild=page.links),
                destination='/pages/' + handle,
                review='Inspect text, rights, links, redirects and target collisions. Dynamic sections and media are excluded.')


def snapshot(obj):
    require(isinstance(obj, dict) and set(obj) == {'storeId', 'themeId', 'files'}, 'Expected storeId, themeId, files')
    for k in ('storeId', 'themeId'):
        require(isinstance(obj[k], str) and THEME_ID.fullmatch(obj[k]), f'Invalid {k}')
    require(isinstance(obj['files'], dict) and 0 < len(obj['files']) <= 60, 'Supply 1 to 60 files')
    result = {}
    for path, value in obj['files'].items():
        require(THEME_PATH.fullmatch(path) and '..' not in path, 'Unsupported content file path')
        doc = decode(value) if isinstance(value, str) else value
        require(isinstance(doc, dict), 'Content files must be JSON objects')
        result[path] = doc
    return obj['storeId'], obj['themeId'], result


def canonical(obj):
    return json.dumps(obj, sort_keys=True, ensure_ascii=False, allow_nan=False)


def delta(a, b, path=''):
    if type(a) is type(b) and isinstance(a, dict):
        for key in sorted(set(a) | set(b)):
            sub = path + '/' + key.replace('~', '~0').replace('/', '~1')
            if key not in a or key not in b:
                yield {'path': sub, 'op': 'add' if key in b else 'remove'}
            else:
                yield from delta(a[key], b[key], sub)
    elif canonical(a) != canonical(b):
        yield {'path': path, 'op': 'replace', 'before': a, 'after': b}


def change(before, after, current=None):
    store, theme, old = snapshot(before)
    store2, theme2, new = snapshot(after)
    require(store == store2, 'Cross-store change refused')
    require(old.keys() == new.keys(), 'Supply identical paths. This tool cannot delete or restore missing files.')
    files = [p for p in sorted(old) if canonical(old[p]) != canonical(new[p])]
    result = dict(storeId=store, beforeThemeId=theme, afterThemeId=theme2,
                  changes={p: list(delta(old[p], new[p])) for p in files})
    if current is not None:
        now_store, now_theme, now = snapshot(current)
        require((store, theme2) == (now_store, now_theme) and canonical(new) == canonical(now), 'Draft changed or target mismatch')
        require(bool(files), 'No changes to restore')
        result.update(tool='theme_push_draft', arguments=dict(themeId=theme2, files={p: old[p] for p in files}),
                      review='Verify target is an editable draft derived from this baseline. Validate and request confirmation before applying.')
    return result


def compare(a, b):
    def index(item):
        version = item['version']
        checks = version['checks']
        keys = [c['key'] for c in checks]
        require(all(isinstance(k, str) and k.strip() for k in keys) and len(keys) == len(set(keys)), 'Missing or duplicate check keys')
        return version, {c['key']: c for c in checks}
    start, past = index(a)
    end, present = index(b)
    require(a['organizationId'] and a['organizationId'] == b['organizationId'] and start['themeId'] and
            start['themeId'] == end['themeId'] and start['id'] and end['id'] and start['id'] != end['id'], 'Require two versions of one theme and organization')
    changed = []
    for key in sorted(set(past) | set(present)):
        x, y = past.get(key, {}), present.get(key, {})
        if canonical(x) != canonical(y):
            changed.append(dict(key=key, before=x.get('status', 'missing'), after=y.get('status', 'missing'),
                                fix=y.get('fix'), findings=y.get('findings', [])))
    blocked = sorted(k for k, row in present.items() if row['status'] != 'passed')
    missing = sorted(set(past) - set(present))
    ok = end['status'] == 'CHECKS_PASSED' and end['checksComplete'] is True and len(present) == 15 and not blocked and not missing
    return dict(organizationId=b['organizationId'], themeId=end['themeId'], fromVersionId=start['id'], toVersionId=end['id'],
                changes=changed, missing=missing, blocked=blocked, storedChecksPassed=ok,
                review='Recheck current API results, listing and active submissions. This report grants no approval.')


def main():
    p = argparse.ArgumentParser(description=__doc__)
    commands = p.add_subparsers(dest='action', required=True)
    build = commands.add_parser('plan')
    build.add_argument('csv')
    build.add_argument('--currency', required=True)
    build.add_argument('--language')
    move = commands.add_parser('migrate')
    move.add_argument('source')
    move.add_argument('--handle', required=True)
    move.add_argument('--authorized', action='store_true')
    for cmd in ('diff', 'undo', 'compare'):
        c = commands.add_parser(cmd)
        c.add_argument('files', nargs=3 if cmd == 'undo' else 2)
    args = p.parse_args()
    try:
        if args.action == 'plan':
            result = plan(args.csv, args.currency, args.language)
        elif args.action == 'migrate':
            result = migrate(args.source, args.handle, args.authorized)
        else:
            fn = compare if args.action == 'compare' else change
            result = fn(*(decode(read(file)) for file in args.files))
        print(json.dumps(result, ensure_ascii=False, allow_nan=False, indent=2))
    except (OSError, InvalidOperation, ValueError, TypeError, KeyError, AttributeError, RecursionError, http.client.HTTPException) as e:
        p.error(str(e) if type(e) is ValueError else 'Check input files, URL and format')


if __name__ == '__main__':
    main()
