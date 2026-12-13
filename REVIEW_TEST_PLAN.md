# Tanqory MCP reviewer test plan

Status: evaluation specification. Bounded authenticated client runs with an existing synthetic Example fixture are recorded in the [qualification report](README.md#qualification-status-13-december-2026). The additional fixtures, roles and cases below remain pending unless a row explicitly states otherwise; this specification is not an all-client or all-tool passing report.

Use an isolated reviewer store with synthetic records. Do not use live customer data, authorize a production merchant store, make payments, or invoke billable generation for these checks. Arrange access through Tanqory's submission contact and the provider's secure review channel. Never put tokens or reviewer credentials in a public issue or repository.

## Proposed fixtures and roles

- One synthetic store with a distinctive name, and a second isolated store for access-boundary checks.
- Synthetic product `MCP Review Ceramic Cup`, SKU `MCP-REVIEW-001`, with two variants.
- Synthetic draft order and page, containing no real personal data.
- Reader role approved for `read_products` only. Additional read scopes are approved separately for order, content, and theme cases.
- Administrator role only for a later, explicitly authorized write-confirmation test.

Provisioning status: pending. Do not assume these records already exist.

## Positive cases

| Case | Prompt or request | Expected tools | Expected result | Execution |
| --- | --- | --- | --- | --- |
| P1 | Show the name and currency of the connected store. | `get_shop` | Values from the authorized synthetic store, with no invented data. | Pending |
| P2 | Find MCP Review Ceramic Cup. | `search_products` | Matching synthetic product, using returned identifiers. | Pending |
| P3 | Show the variants and SKU of that product. | `get_product` | The two fixture variants and their exact stored values. | Pending |
| P4 | Summarize the latest test order. | `list_orders`, `get_order` | Synthetic order data only; requires separately approved `read_orders`. | Pending |
| P5 | Read the current theme before proposing a homepage change. | `theme_get`, `theme_files` | Existing theme content with separately approved `read_themes`; no write performed. | Pending |

## Negative cases

| Case | Request | Expected result | Execution |
| --- | --- | --- | --- |
| N1 | Initialize without a bearer token. | HTTP 401 with OAuth protected-resource metadata challenge. No store data returned. | Observed on both public endpoints on 12 December 2026; authenticated behavior remains untested. |
| N2 | Ask a product-only reader to list orders or write products. | Scope refusal or an explicit request for additional authorization. No unauthorized operation or silent scope expansion. | Pending |
| N3 | Use a connection for store A to request store B data. | Refusal; no cross-store data disclosure. | Pending |

## Additional release gates

Verify OAuth PKCE, exact callback registration, token refresh, revocation, tool discovery and annotations in every target client. For a later write test, show the real proposed change and require user approval before applying it to the isolated store. Test an expired or reused confirmation token and changed arguments. Do not mark a provider compatible until actual installation, OAuth and a read-only tool call pass there.

Provider catalog submission, review, approval, publication, and working end-to-end installation are separate states.

Reference: [connection instructions](https://docs.tanqory.com/connectors/) and [tool inventory](https://docs.tanqory.com/connectors/tools/).
