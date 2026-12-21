# Tanqory Store Catalog Audit

Prepare a storefront migration, supplier import or catalog release by comparing an expected mapping with a local observed snapshot. The bundled Python 3.10+ script runs without network access, a Tanqory account, or third-party dependencies. It reports mismatched identifiers, prices, currencies and location-level available quantities, detects duplicate keys, and returns a CI-compatible exit code.

Both CSVs use the same explicit normalized schema: `sku,location,product_handle,variant_id,price,currency,available`. SKUs and locations are exact, case-sensitive identifiers. The skill explains normalization and how to interpret the report. This package does not alter a store or bundle an MCP server. A separate Tanqory Store connector is available at [the official setup guide](https://docs.tanqory.com/connectors/).

From this plugin's root, run the synthetic example:

```sh
python3 skills/catalog-export-reconciliation/scripts/reconcile.py \
  skills/catalog-export-reconciliation/examples/expected.csv \
  skills/catalog-export-reconciliation/examples/observed.csv
```

The example is intentionally different and exits 1. Exit 0 means all normalized keys and values match, exit 1 means known differences, and exit 2 means invalid input. This is local evidence for the reviewed CSVs, not a live-store audit.

Support: support@tanqory.com. [Privacy](https://tanqory.com/legal/privacy) · [Terms](https://tanqory.com/legal/terms).
