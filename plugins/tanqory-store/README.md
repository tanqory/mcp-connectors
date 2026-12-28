# Tanqory Store

Work with products, collections, orders, customers, content and themes in one Tanqory store. The plugin supplies a remote MCP server connection and workflow guidance. The tools available to Claude depend on the store you select and the permissions you approve.

## Connect in Claude

Select Add and sign in to Tanqory. Choose one store and review its requested permissions before approving access. For your first check, ask Claude for the store name and currency without making changes. Use a separate connection for each additional shop.

## Check changes before approving

The catalog audit reads data. Other tools available to your account can change live prices, inventory, customer records or store access, publish a theme, remove content or send order emails. Review the store, exact records and customer impact before approving a change. Some operations incur charges or cannot be undone.

Start with a read-only request. These example prompts exercise the documented Store tools if the corresponding scopes have been approved:

- "Confirm the connected store name and currency using `get_shop`."
- "Find active products with `search_products` that match my product keyword and summarize their names and statuses."
- "Count unfulfilled orders for the last seven days using `count_orders`. Report the date range and count."

Check the required scopes in the Tanqory tool catalog. Confirm the exact store and proposed change before approving any write call. Some model-backed tools may incur charges under the selected Tanqory plan.

## Catalog contract audit skill

Use `tanqory-catalog-contract` to audit a storefront integration against an approved test fixture. For example, ask the plugin to compare the expected product SKU, currency, price and available inventory with the selected store, then identify the specific mapping or verification blocker. The [workflow](skills/tanqory-catalog-contract/SKILL.md) explains the read-only procedure, and the [synthetic report](skills/tanqory-catalog-contract/references/contract-example.md) shows expected, observed and unverified outcomes.

## Data handling

The installed bundle contains connection configuration, workflow guidance, documentation and brand assets. The connector uses the Tanqory MCP server over HTTPS. The Tanqory API handles OAuth authorization, dynamic client registration and token exchange. The client opens Tanqory sign-in for authorization. The plugin ships without local MCP executables, dependency installers, hooks or embedded credentials.

The client transmits the user-directed tool arguments to Tanqory and receives tool responses, which can include merchant or customer information within the approved scopes. For operations such as reading orders or customers, the response may contain personal information. Request and display only the information needed for the task. Content sent to the service for model-backed operations is processed as described in Tanqory's published service policies. Claude processes the conversation and the returned tool results under your applicable Anthropic customer agreement or the Anthropic Privacy Policy.

The client handles the OAuth credentials and connection. Tanqory enforces the authorized scopes and store access. You can revoke Tanqory access in your account's Security settings under Devices, as described in the connection guide.

## Support

If a request is denied, check the selected store, the scope required by the tool and the signed-in merchant's role. Reauthorize only after reviewing the requested access. If a tool is absent, check the setup guide linked from the listing and the current list of available tools in your client.

Tanqory updates the hosted server separately. The listing links to the setup guide, support, privacy policy and terms.
