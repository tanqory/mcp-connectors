# Factory Droid and Tanqory MCP

Merge [clients/factory.mcp.json](clients/factory.mcp.json) into a project `.factory/mcp.json`. The file declares the hosted Store and separate Partners OAuth connections. Review the selected store or partner organization before allowing access.

For separate stores, replace the Store URL with `https://mcp.tanqory.com/stores/<handle>` and use a distinct server name. Existing portable Claude Code plugins may also be imported by Droid, as described in its [plugin documentation](https://docs.factory.com/harness/plugins).

For the synthetic Example Store read check, the isolated project used:

```json
{
  "mcpServers": {
    "tanqory-store-qa": {
      "type": "http",
      "url": "https://mcp.tanqory.com/stores/example",
      "enabledTools": ["get_shop"],
      "oauth": {
        "scopes": ["read_products", "read_inventory", "read_themes"],
        "resource": "https://mcp.tanqory.com/stores/example"
      }
    }
  }
}
```

`droid mcp auth` authenticates enabled remote servers that need sign-in. Run it from an isolated test project and inspect the complete server list first. The tested consent selected only Example and three reads. It also explained that creating a new store requires separate approval each time. No store was created. Droid stores OAuth tokens globally in the system keyring or a fallback file, rather than per project.

## Native qualification on 13 December 2026

The official Factory Droid1.33.0 macOS ARM64 binary was downloaded from Factory's official release host and matched its published SHA256. Its own OAuth callback reported success. A bounded retest then loaded the deferred `get_shop` schema using native ToolSearch and invoked `tanqory-store-qa__get_shop` exactly once with empty arguments. The actual hosted response was Example / THB / Asia/Bangkok; no write or other hosted tool was called.

The retest used a deterministic loopback-only OpenAI-compatible model fixture with a process-wide one-call cap, the server's `enabledTools` allowlist, and `--only-tools MCP:tanqory-store-qa/get_shop`. It disabled telemetry and cloud session sync with official runtime flags. Native logs reported zero Factory credits; no hosted model was used. The native process exited and the local fixture stopped afterward.

An earlier fixture run failed its one-read protocol by repeating six successful reads when native tool-call IDs were rewritten. That failure remains recorded separately. The later bounded retest verified exactly one actual read directly from native session logs.

This qualifies the bounded Store transport and executor only. Partners, other tools, live-model behavior, and public curated-directory acceptance remain separate checks.

References: [Factory MCP](https://docs.factory.com/harness/mcp), [custom local models](https://docs.factory.com/model-independence/byok).
