---
name: catalog-export-reconciliation
description: Reconcile normalized local CSV snapshots before a Tanqory Store supplier import, migration, stock sync or storefront catalog release. Run the bundled deterministic comparator to expose duplicate SKU-location identities, missing rows, excess rows and exact field mismatches, even offline.
---

# Catalog export reconciliation

Use this skill when the developer has an expected catalog contract (supplier or migration specification) and an observed snapshot from their integration. Never obtain data from an account without separately authorized access. Run the comparator against the files the user designates; it uses only local CSV files and standard-library Python.

1. Confirm the two snapshots describe the same intended store, currency rules, inventory timestamp and stock definition. For the comparison, `available` means available units at the named location. Do not convert on-hand, committed or incoming counts into available units without a documented rule.
2. Map each relevant input into a normalized CSV with these columns:

   | Column | Meaning |
   | --- | --- |
   | sku | exact variant SKU |
   | location | exact stable stock-location key |
   | product_handle | exact expected storefront handle |
   | variant_id | exact variant mapping ID |
   | price | nonnegative decimal price in major currency units |
   | currency | uppercase three-letter currency code |
   | available | integer available quantity |

   Preserve identifiers as text, including leading zeros and case. Use one row per SKU and location. Do not invent an ID or fill an unknown quantity with zero. If a source lacks a required field, report that normalization blocker and request the missing data. Use a temporary normalized file instead of modifying the original export.
3. Resolve [the bundled comparator](scripts/reconcile.py) relative to this skill's directory and run it with Python 3.10 or newer:

   ```sh
   python3 /absolute/path/to/reconcile.py /path/to/expected.csv /path/to/observed.csv
   ```

   The script prints JSON. Exit 0 means identical normalized records; 1 means differences (including missing and unexpected keys); 2 means invalid data or an I/O error. Price representations are compared as decimal values without binary floating-point rounding. Preserve the report in the developer's chosen output location when requested.
4. Group differences by SKU/location, identify the exact source field and decide who should verify it. A missing location row is not zero availability. Do not create or update products, prices or inventory based on this output. A later live-store action needs the separately installed connector, merchant approval and the server's confirmation flow.

Try the bundled [expected CSV](examples/expected.csv) and [observed CSV](examples/observed.csv) without credentials. They produce one missing key, one unexpected key and one changed row (price and availability). The result is local release evidence, not Tanqory certification.
