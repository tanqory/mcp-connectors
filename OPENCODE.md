# OpenCode V2 and Tanqory MCP

Use the official `@opencode/cli` package and merge [clients/opencode.json](clients/opencode.json) into `opencode.json` or `opencode.jsonc`. V2 uses `mcp.servers`; V1 settings have a different shape. Change the Store URL to the store you intend to authorize.

For an isolated Example-store read check:

```json
{
  "$schema": "https://opencode.ai/config.json",
  "mcp": {
    "servers": {
      "tanqory-store-qa": {
        "type": "remote",
        "url": "https://mcp.tanqory.com/stores/example",
        "oauth": { "scope": "read_products read_inventory read_themes" }
      }
    }
  }
}
```

Run `opencode mcp auth --standalone tanqory-store-qa`, or authenticate using `/mcps`. Inspect the store, read permissions and callback before approving. Consent also explains that opening a new store requires a separate approval in OpenCode each time. This check did not create a store. The client may retain its OAuth token; end access through Tanqory Security > Devices when no longer needed.

## Verified on 13 December 2026

Official OpenCode 2.5.1 completed native OAuth with PKCE S256, its official CIMD client metadata URL, the exact Example resource and the three read scopes above. The first token exchange was rate-limited with HTTP 429; after the server's prescribed cooldown, a fresh native flow succeeded. Do not repeatedly retry a rate-limited exchange or copy callback codes.

The native MCP executor then invoked `tanqory-store-qa_get_shop` once with `{}` and returned Example / THB / Asia/Bangkok. No write was requested or executed. The isolated project denied every action except that exact read and disabled Code Mode.

A deterministic loopback-only OpenAI-compatible fixture selected the tool call. The official client execution and hosted Tanqory response were real; no hosted model or paid model API was used. This qualifies bounded Store transport and execution, not live-model quality, other Store tools, Partners, or a marketplace listing. The native CLI exited and the local fixture was stopped afterward.

References: [OpenCode MCP servers](https://opencode.ai/docs/mcp-servers/), [V2 permissions](https://opencode.ai/docs/permissions/), [custom providers](https://opencode.ai/docs/providers/).
