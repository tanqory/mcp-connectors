---
name: tanqory-catalog-contract
description: Audit a Tanqory storefront or commerce integration against an expected product, variant, price, and inventory contract. Use when debugging SKU mappings, availability logic, or a pre-release catalog integration in GitHub Copilot or other supported clients.
---

# Verify a storefront catalog contract

Use the Store connector to compare a bounded set of actual catalog records with the expectations in the application or an approved test fixture. Produce an integration defect report that identifies which mapping or store record needs attention. This workflow is read-only in Tanqory.

## 1. Establish the expected contract

Obtain the selected store, expected currency, product name or known product identifier, expected variant SKUs, and the fields to verify. Obtain these expectations from the user's test fixture or integration specification. Use the local code only to explain how the integration maps fields. Keep merchant expectations and Tanqory observations distinct. If either is missing, report the missing input instead of treating the current store values as the expected contract.

For a stock check, establish whether the contract concerns the stock available to sell or a different inventory quantity, the target fulfillment location, and the expected amount. Do not infer that all locations fulfill online orders or that an unspecified quantity means zero.

Use a synthetic fixture or an expressly approved store. Request only the necessary read permissions. The [Tanqory tool reference](https://docs.tanqory.com/connectors/tools/) documents scope requirements. Installing the plugin is separate from approving OAuth access.

## 2. Collect evidence in Tanqory

1. Call `get_shop` (`read_products`). Compare store name and currency with the expected contract. If the shop is wrong or cannot be identified unambiguously against the request, stop and ask the user to select the correct OAuth store. Omit the returned contact email from the report.
2. Where an expected product identifier is unavailable, call `search_products` (`read_products`) with the expected product name. Inspect the bounded results and select the exact product. Use the identifier returned by Tanqory for `get_product`. If more than one result matches the product, retain candidates and ask the user to resolve the ambiguity. Do not choose the first result.
3. Call `get_product` (`read_products`) for the selected identifier. Match variants by exact SKU from the fixture. Flag blank or duplicate matching SKUs as mapping problems. Compare variant price, compare-at price, barcode, or stock policy only when the corresponding expectation and store field are available. Keep numeric price and currency separate from display formatting. A missing compare-at price is not a zero-priced discount. Do not assume money units when the format is unspecified.
4. When inventory is in scope, use `list_locations` (`read_inventory`) to establish the requested location's identity, active status and online fulfillment eligibility, then `get_inventory` (`read_inventory` and `read_products`) with the matched product or SKU. Match the inventory record to the exact variant and location. Tanqory reports available, on-hand, committed and incoming quantities separately. Use **available** for a contract about units currently available to sell. An unlisted location does not stock that product, according to the documented inventory result. If the location or inventory query itself could not be inspected, mark it unverified instead of inferring zero.
5. When OAuth or a read scope prevents a check, stop that part of the audit and include the required scope in the report. Continue other authorized reads. Keep an absent result, a redacted field, an unsuccessful call, and a confirmed value separate. Do not grant, broaden or request unrelated access to complete this skill.

## 3. Evaluate the integration mapping

Use the following rules against the observed values and, when the user provides the integration source, locate the exact field mapping or transformation that accounts for a discrepancy.

| Condition | Result and next action |
| --- | --- |
| Shop identity or currency conflicts with the fixture | Block the audit. Correct the selected store or explicitly agree to a different expected currency. |
| Product search is ambiguous or multiple variants share the requested SKU | Block the mapping for that SKU. Request the exact product/variant identifier. |
| Known variant price or compare-at price differs from the fixture | Flag a mismatch. Check decimal precision, currency formatting and optional compare-at handling in the integration. |
| Available quantity differs from the fixture while on-hand or incoming matches | Flag a mismatch. Check whether the application uses the correct available quantity rather than adding stock that is committed or incoming. |
| Location does not stock the product | Flag the location mapping. A missing stock location is distinct from an observed stock row containing zero. |
| Location is inactive or does not fulfill online orders | Flag the location selection when the contract is about online fulfillment. |
| Query is denied, incomplete or required field is absent | Mark the corresponding check unverified and record the reason. |
| Observed value equals the independently supplied expectation | Mark that check as passing. |

If the user requests code diagnosis, identify the relevant mapping and show a proposed correction and a regression test using synthetic values. A catalog mismatch may be caused by store data, the integration, or a mistaken fixture. Do not assign a root cause without source evidence. This skill does not edit catalog records, prices, inventory, orders or publications, nor does it call generation or purchase tools. A later store change requires a separate exact request and the platform's applicable confirmation flow.

## 4. Produce a concise report

Include a timestamp, the confirmed store and currency, the selected product identifiers and SKUs, and one row per requested field. Use columns `SKU`, `Location (if applicable)`, `Field`, `Expected`, `Observed`, `Outcome`, and `Evidence/tool`. Include the relevant source file and line if integration code was inspected. Do not export raw store responses or customer data. Conclude whether the requested fixture checks are passing, have mismatches, or cannot yet be verified.

Use [the worked synthetic example](references/contract-example.md) to check the logic of the report before evaluating a real store. It demonstrates the difference between an inventory mismatch and an authorization failure, and is not a live result.
