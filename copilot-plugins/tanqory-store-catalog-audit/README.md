# Tanqory Store Catalog Audit

Catch a migration that sends an old quickstart link to an API reference or an old product link to another item, even when the destination exists. Run the same checks on a documentation site, a blog or a storefront. The tool takes built HTML and redirect files. It runs with Python 3.10+ offline, without a Tanqory account, server, crawler or external packages.

```sh
copilot plugin marketplace add tanqory/mcp-connectors
copilot plugin install tanqory-store-catalog-audit@tanqory
```

Ask Copilot to “Check the docs migration from ./old to ./dist with ./dist/_redirects. Which older aliases change destination? Show failing anchors and produce a JUnit report.”

## Reproduce a migration failure

From the plugin directory, run the supplied example. Both destination files exist.

```sh
cd skills/catalog-export-reconciliation
python3 -B -m unittest discover -s scripts
python3 -B scripts/routes.py examples/move/before examples/move/after examples/move/broken.csv --existing examples/move/existing.csv
python3 -B scripts/routes.py examples/move/before examples/move/after examples/move/fixed.csv --existing examples/move/existing.csv --format junit
```

The first rehearsal exits 1. The two pages have been swapped, the inherited alias `/v1` now resolves to the wrong document, and a bookmarked `#install` heading is lost. Correcting two rules resolves all four failing cases. The JUnit run exits 0. Each failure includes its path through the redirect graph and the referring line when available.

## Run in CI

Pass two unpacked static HTML builds. Read the complete [workflow](skills/catalog-export-reconciliation/SKILL.md) for URL conventions. Store output only in a fresh private workspace. JSON is the default. JUnit is suitable for test reporting. Invalid inputs exit 2 with a JSON error.

- For generic sites, use a stable `<meta name="migration-id" content="quickstart">` in both builds to identify a page even after renaming it. Without IDs the tool can still check reachability, internal anchors and canonical links.
- For stores, top-level Product JSON-LD and Product entries in `@graph` with string SKUs also supply identity. Optionally pass `--catalog old.csv new.csv` to use normalized SKU mappings to `/products/{handle}`. Split destinations, missing products and ambiguous matches require review.
- Supply a `Redirect from,Redirect to` CSV. Add `--existing export.csv` to model replacing existing exact rules, including aliases upstream of the change. A header-only file represents an empty plan.
- Alternatively use a file named `_redirects` or ending in `.redirects` with the supported [Workers rules](https://developers.cloudflare.com/workers/static-assets/redirects/). Put exact local paths first, then ordered trailing `/*` rules with optional `:splat` in the destination path. Use one combined file for wildcard checks. The tool exercises known paths only. Named parameters, query rules, external redirects and rewrites fall outside this model.
- Set `--origin https://docs.example.org` to include absolute links on that origin. Otherwise only relative URLs and the synthetic origin are local. Checks omit external links and common binary downloads. Link queries do not select pages. The model carries fragments through redirects unless a rule supplies another fragment. Confirm actual router behavior on staging.
- Use `--format draft` to print a partial CSV for proposed moves. Each suggestion needs an unambiguous surviving identity, no competing rule or active source page, and matching known bookmark anchors. Review it together with the JSON and rerun the complete plan. Nothing is imported or deployed.

The checker limits each build to 30,000 HTML pages and 128 MB, with up to 4 MB per HTML or rules file, 100,000 checks and 32 hops. No JavaScript execution, HTTP requests or verification of a live CDN takes place.

## Local inventory workflows

A warehouse recount can be correct at noon and unsafe to import after an order arrives. The stock planner reads the original product export and location inventory files, resolves the variants and checks proposed counts against a fresh export before creating local review files. It runs offline with Python 3.10+ and the standard library. It never contacts a store.

## Try a three-way stock check

From the plugin root, run the synthetic example. The first command simulates an intervening order. The second simulates an unchanged fresh snapshot by reusing synthetic files only.

```sh
cd skills/catalog-export-reconciliation
python3 scripts/stock_plan.py examples/products.csv examples/matrix.csv \
  --baseline examples/north.csv --baseline examples/south.csv \
  --fresh examples/north-after-order.csv --fresh examples/south.csv
python3 scripts/stock_plan.py examples/products.csv examples/matrix.csv \
  --baseline examples/north.csv --baseline examples/south.csv \
  --fresh examples/north.csv --fresh examples/south.csv --stage review
python3 -B -m unittest discover -s scripts
```

The first command exits 1. The North location has a new commitment and only seven available units. The change to ten is stale and blocks the whole batch. The second exits 0 with three planned changes, one unchanged item and two location batches. The second variant has no SKU. Its handle and two option values resolve it to the exported variant ID. Try [physical counts](skills/catalog-export-reconciliation/examples/counts.csv) in place of the matrix for a different quantity basis.

## Prepare a review

- Export the full Products CSV and a separate Inventory CSV from each affected location in Tanqory Admin. Keep the exact SKU, handle, option values and IDs. Product image continuation rows are skipped. Include the locations involved in the change. Use UTF-8 CSV with English headers. Preserve identifiers as text. The tool cannot infer a store or the time of an export.
- Supply a proposed native inventory file with one changed quantity basis per row, a wide Available matrix with location headings, or All states with Location and On hand (current) or On hand (new). Never supply an aggregate across locations. A blank matrix value skips that location. Unknown columns in the matrix, contradictory IDs, ambiguous variants, duplicate keys and holds exceeding a proposed physical count block staging.
- For live data always obtain distinct new exports immediately before staging. The fresh snapshot must cover every requested stock row. The program checks quantities and file fingerprints but cannot prove freshness. Exit 0 means a completed rehearsal with no conflicts. Exit 1 means conflicts and exit 2 means invalid input or a file error.
- A new output directory contains review.json and one pair of forward and restore CSVs per location and quantity basis with changes. Keep the folder private. Each file contains only Variant ID and one quantity column. Select the matching location in Admin. Compare against another export if anything has changed. Never import a restore file automatically. Recheck the post-change values, orders and holds first. The snapshots provide no concurrency lock.

## Existing normalized comparison

Prepare a storefront migration, supplier import or catalog release by comparing an expected mapping with a local observed snapshot. The bundled Python 3.10+ script runs without network access, a Tanqory account, or third-party dependencies. It traces SKU moves, product splits, merges and handle reuse across locations. It reports mismatched identifiers, prices, currencies and location-level available quantities, detects duplicate keys, and returns a CI-compatible exit code.

Both CSVs use the same explicit normalized schema: `sku,location,product_handle,variant_id,price,currency,available`. SKUs and locations are exact, case-sensitive identifiers. The skill explains normalization and how to interpret the report. This package does not alter a store or bundle an MCP server. A separate Tanqory Store connector is available at [the official setup guide](https://docs.tanqory.com/connectors/).

Return to the plugin root to run the normalized comparison:

```sh
python3 skills/catalog-export-reconciliation/scripts/reconcile.py \
  skills/catalog-export-reconciliation/examples/expected.csv \
  skills/catalog-export-reconciliation/examples/observed.csv
```

The example is intentionally different and exits 1. Exit 0 means all normalized keys and values match, exit 1 means known differences, and exit 2 means invalid input. This is local evidence for the reviewed CSVs, not a live-store audit.

Support: support@tanqory.com. [Privacy](https://tanqory.com/legal/privacy) · [Terms](https://tanqory.com/legal/terms).
