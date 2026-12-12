# Kilo setup

Merge [clients/kilo.json](clients/kilo.json) into a project `kilo.json` or `kilo.jsonc`.
Keep any existing servers and settings. Use Kilo CLI or the Kilo Code extension's
Settings > MCP panel to manage the connection.

```sh
kilo mcp auth tanqory-store
kilo mcp list
```

Sign in to Tanqory, inspect the requested access, and choose one store. The example
requests product, inventory, and theme reads. In an observed Kilo CLI 7.8.40 login,
the authorization request still included the broader scopes advertised by the
server, despite this explicit starter scope setting. Inspect the actual consent
screen before approving; the configuration alone does not limit the grant.
Authenticated Tanqory tool execution in Kilo remains unqualified.

Partners is disabled in the starter. Enable it only when needed, then run
`kilo mcp auth tanqory-partners` and approve the separate partner-account access.
Do not paste tokens from another client or add an Authorization header as a
workaround. Use Kilo's normal tool approval prompts and Tanqory's confirmation
flow for changes.

References: [MCP configuration](https://kilo.ai/docs/automate/mcp/using-in-kilo-code),
[CLI commands](https://kilo.ai/docs/code-with-ai/platforms/cli-reference).
