# Tanqory Store

Work with products, collections, orders, customers, content and themes in one Tanqory store. The plugin supplies a remote MCP server connection and workflow guidance. The tools available to Claude depend on the store you select and the permissions you approve.

Server: https://mcp.tanqory.com

## Install in Claude

[Open Tanqory Store in Claude](https://claude.ai/plugins/id/9dca08aa-dfcb-4da5-afda-ce2a82d03bdf%40anthropic-plugin-directory?via=directory) and select **Add**. [Follow the setup guide](https://docs.tanqory.com/connectors/claude-store/) to connect the intended store. For tools alone, use the [Tanqory Store MCP connector](https://claude.ai/directory/tanqory-store) by TANQORY PTE. LTD. Choose one connection for the same account.

In Claude Code 2.1.275 or later, install from Tanqory’s own marketplace with this command instead.

```text
/plugin install tanqory-store --marketplace tanqory/mcp-connectors
```

The marketplace edition includes eight Store workflows. The Directory edition includes the catalog audit skill.

[Support](https://tanqory.com/contact) · [Privacy](https://tanqory.com/legal/privacy) · [Terms](https://tanqory.com/legal/terms)

## Connect and use

Install the plugin, connect Tanqory Store in your client and complete Tanqory OAuth. Review the selected store and the requested scopes before granting access. For a different store, use a separate connection with the store-specific address documented in the [connection guide](https://docs.tanqory.com/connectors/).

Start with a read-only request. These example prompts exercise the documented Store tools if the corresponding scopes have been approved:

- "Confirm the connected store name and currency using `get_shop`."
- "Find active products with `search_products` that match my product keyword and summarize their names and statuses."
- "Count unfulfilled orders for the last seven days using `count_orders`. Report the date range and count."

Use the [tool catalog](https://docs.tanqory.com/connectors/tools/) to review the required scopes. Confirm the exact store and proposed change before approving any write call. Some model-backed tools may incur charges under the selected Tanqory plan.

## Catalog contract audit skill

Use `tanqory-catalog-contract` to audit a storefront integration against an approved test fixture. For example, ask the plugin to compare the expected product SKU, currency, price and available inventory with the selected store, then identify the specific mapping or verification blocker. The [workflow](skills/tanqory-catalog-contract/SKILL.md) explains the read-only procedure, and the [synthetic report](skills/tanqory-catalog-contract/references/contract-example.md) shows expected, observed and unverified outcomes.

## Data handling

The installed bundle contains connection configuration, workflow guidance, documentation and brand assets. Its remote server uses HTTPS at `https://mcp.tanqory.com`, with OAuth authorization, dynamic client registration and token exchange at `https://api.tanqory.com`. The client opens Tanqory sign-in for authorization. The plugin ships without local MCP executables, dependency installers, hooks or embedded credentials.

The client transmits the user-directed tool arguments to Tanqory and receives tool responses, which can include merchant or customer information within the approved scopes. For operations such as reading orders or customers, the response may contain personal information. Request and display only the information needed for the task. Content sent to the service for model-backed operations is processed as described in Tanqory's published service policies. Claude processes the conversation and the returned tool results under your applicable Anthropic customer agreement or the [Anthropic Privacy Policy](https://www.anthropic.com/legal/privacy).

The client handles the OAuth credentials and connection. Tanqory enforces the authorized scopes and store access. You can revoke Tanqory access in your account's Security settings under Devices, as described in the connection guide.

[Tanqory Privacy Policy](https://tanqory.com/legal/privacy) · [Terms of Service](https://tanqory.com/legal/terms)

## Support

If a request is denied, check the selected store, the scope required by the tool and the signed-in merchant's role. Reauthorize only after reviewing the requested access. If a tool is absent, check the connection guide above and the current list of available tools in your client.

The [package version](plugin.json) tracks these connection files. Tanqory updates the hosted MCP server separately. Directory acceptance and authenticated runtime compatibility must be verified separately.

[Contact Tanqory support](mailto:support@tanqory.com)

[Support site](https://tanqory.com/contact) · [Security reports](mailto:security@tanqory.com) · [License](LICENSE)

## Workflows in 1.3.0

- [Prepare a campaign against available stock](skills/tanqory-campaign-plan/SKILL.md)
- [Verify a storefront catalog contract](skills/tanqory-catalog-contract/SKILL.md)
- [Find one measurable conversion improvement](skills/tanqory-conversion-review/SKILL.md)
- [Explain a change in sales](skills/tanqory-sales-insights/SKILL.md)
- [Check storefront search visibility](skills/tanqory-seo-review/SKILL.md)
- [Move a site or page into a store](skills/tanqory-site-migration/SKILL.md)
- [Build a shop from one brief](skills/tanqory-store-launch/SKILL.md)
- [Edit a draft from the preview and restore changes](skills/tanqory-theme-studio/SKILL.md)

The client discovers the skills included in this package. Tool availability depends on OAuth permissions. Clients that support MCP Apps can display interactive tool results when the server advertises a view. Other clients keep the standard text and image results.
