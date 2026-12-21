# Synthetic catalog contract example

This is a local example for testing the workflow's decision rules. These fixture names and values are invented for illustration and are not records in any live store.

Expected contract supplied by a storefront developer:

- Shop: `Example Catalog QA`, currency `USD`.
- Product: `Ceramic Cup`, SKU `QA-CUP-RED`.
- Variant price `15.00`, compare-at price `20.00`.
- Location `QA Online Warehouse`, available units `4`. The location must be active and fulfill online orders.

Assume the selected shop, product and SKU were verified by `get_shop`, `search_products` and `get_product`. The recorded price is `15.00`, compare-at price `20.00`. Assume the `list_locations` result identifies `QA Online Warehouse` as active and enabled for online fulfillment. The illustrative `get_inventory` values for the matched variant/location are available `0`, on hand `4`, committed `4`, incoming `10`.

The expected report is:

| Field | Expected | Observed | Outcome |
| --- | --- | --- | --- |
| Currency | USD | USD | Pass |
| Price | 15.00 | 15.00 | Pass |
| Compare-at price | 20.00 | 20.00 | Pass |
| Online fulfillment location | Active and fulfills online orders | Active and fulfills online orders | Pass |
| Available units | 4 | 0 | Mismatch |

Even though on-hand is `4`, the storefront should not use that quantity to satisfy an expectation about available units. Incoming `10` is separately reported stock. The observed discrepancy supports a targeted check of the stock field used in the storefront code. It does not by itself establish that the code is faulty or that the Tanqory value should be changed.

Two independent alternatives exercise different reporting branches:

- If `get_inventory` succeeds but omits `QA Online Warehouse`, flag the location mapping. The documented absence indicates this product does not stock that location; do not manufacture an available-quantity record.
- If `get_inventory` is denied because `read_inventory` is not approved, report inventory as unverified and leave observed quantity blank. The price results remain passing. Permission failure is not evidence of zero stock.

No store mutation is necessary for any of these cases.
