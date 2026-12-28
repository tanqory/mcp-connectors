# Connect Tanqory in Mistral Studio

Choose a service below. You can add either one as a private MCP connector in [Mistral Studio](https://console.mistral.ai/connectors). You need permission to create connectors in your Mistral workspace. Setup uses the server URL directly. No repository, ZIP file or API key is needed.

| Service | Server and Resource URL | Permissions for the first check |
| --- | --- | --- |
| Tanqory Store | `https://mcp.tanqory.com` | `read_products`, `read_inventory`, `read_themes` |
| Tanqory Partners | `https://mcp.tanqory.com/partners` | `partners` only |

## Store

1. Select **New connector → Add custom connector → MCP**. Enter `https://mcp.tanqory.com` in **Server**. Give it a recognizable name.
2. Wait for **OAuth 2.1**. Open **Advanced OAuth Settings**. Keep **Dynamic Registration (DCR)** and **PKCE (S256)**. Check that **Resource URL** matches **Server** exactly.
3. Studio can preselect the full set of store scopes, including write access. For a read-only first check, clear every scope except `read_products`, `read_inventory` and `read_themes`.
4. Choose **Create and connect**. On the Tanqory consent page check the three permissions, select one store and approve only if the store and permissions match your intent.
5. Ask “What is the name, currency and time zone of my connected store?” Compare the response from `get_shop` with your store settings before proceeding.

To restrict selection to one store, use `https://mcp.tanqory.com/stores/<handle>` in both URL fields, replacing `<handle>` with the actual store handle. A read connection cannot save a theme. Do not approve a separate store creation request for this check.

## Partners

1. In **New connector → Add custom connector → MCP**, enter `https://mcp.tanqory.com/partners`.
2. Open **Advanced OAuth Settings** after detection. Confirm **Dynamic Registration (DCR)**, **PKCE (S256)** and the full URL including `/partners` in **Resource URL**. Select only `partners`.
3. Choose **Create and connect**. Check your partner organizations and role before granting access. This scope includes actions that may change a development store or a theme. The first check only needs a read.
4. Ask “List my partner organizations and my role in each.” Compare the `partner_organizations` response with the developer portal. Decline any request to create a store, install a theme, submit it or withdraw it during this check.

## If you cannot connect

- **Wrong permissions or store picker on Partners**. Stop at consent. Verify the URL and scopes for the service above. Keep the two services in separate connectors.
- **An existing connector has the wrong settings**. In the connector menu, select **Edit OAuth configuration**. Changes apply to new connections. Check the new consent screen before approving.
- **The Debugger reports `invalid_target`**. The [Debugger](https://docs.mistral.ai/studio/connectors/debugger) can omit the OAuth resource. Use **Add custom connector** and check **Resource URL** as above. Keep authorization codes, tokens and consent links private.
- **No results**. Check the selected Mistral workspace, the active connection and your role in Tanqory. An organization with no themes or a store with no mobile drafts can return an empty list.

See [Mistral's connector guide](https://docs.mistral.ai/studio/connectors/management) for private connectors and [Vibe Code setup](PLUGINS.md#mistral-vibe-code) for local plugin installation. A private connection does not establish a public Marketplace listing.
