# Tanqory in Kiro

Connect Kiro to Tanqory’s hosted Streamable HTTP servers with OAuth and PKCE. A Tanqory account and membership of the selected store, or the partner account for Partners, are required. No local server, API key or copied bearer token is needed.

## Choose a setup method

[Install the Store or Partners Power](powers/README.md) from a local copy of this repository, or use the direct connection below. Choose one method for each server to avoid duplicate tools. A Power bundles a remote MCP connection with usage instructions. Kiro CLI 3.11.1 installed and removed both Powers in a clean profile. Sign-in and tool access require separate verification.

## Add a connection

Choose the connection you need, inspect its configuration in Kiro, then complete Tanqory sign-in and consent:

- [tanqory-store](https://kiro.dev/launch/mcp/add?name=tanqory-store&config=%7B%22url%22%3A%22https%3A%2F%2Fmcp.tanqory.com%22%2C%22oauthScopes%22%3A%5B%22read_products%22%2C%22read_inventory%22%2C%22read_themes%22%5D%2C%22disabled%22%3Afalse%2C%22autoApprove%22%3A%5B%5D%7D)
- [tanqory-partners](https://kiro.dev/launch/mcp/add?name=tanqory-partners&config=%7B%22url%22%3A%22https%3A%2F%2Fmcp.tanqory.com%2Fpartners%22%2C%22oauthScopes%22%3A%5B%22partners%22%5D%2C%22disabled%22%3Afalse%2C%22autoApprove%22%3A%5B%5D%7D)

Alternatively, merge `clients/kiro.mcp.json` into the MCP configuration opened from Kiro’s settings. Keep each store as a separate named connection; a specific store can use `https://mcp.tanqory.com/stores/<handle>`.

## Permissions and verification

The Store starter requests only `read_products`, `read_inventory` and `read_themes`. Explicit scopes are necessary because Kiro’s default OpenID scopes are not Tanqory merchant permissions. Partners uses the separate `partners` scope. `autoApprove` stays empty. Before approving consent, check the account, store and requested access.

After connecting, verify `get_shop`, a small `search_products` query, and `theme_get`. Do not infer a successful connection from configuration alone. Authenticated Kiro tool calls have not yet been qualified; the existing authenticated QA was performed in Claude.

For writes or other domains, consult the current [Tanqory tool catalog](https://docs.tanqory.com/connectors/tools/), request only the additional scopes needed, and complete fresh consent. Each supported write still requires Tanqory’s preview and confirmation. A configuration change cannot enlarge an existing OAuth grant.

Hosted service use remains subject to [Tanqory Terms](https://tanqory.com/legal/terms) and [Privacy](https://tanqory.com/legal/privacy).

Configuration references: [Kiro MCP configuration](https://kiro.dev/docs/mcp/configuration/) and [publisher install links](https://kiro.dev/docs/mcp/share/).
