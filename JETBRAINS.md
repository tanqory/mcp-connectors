# Tanqory in JetBrains clients

## Junie CLI and Junie in ACP clients

Merge [clients/junie.mcp.json](clients/junie.mcp.json) into the project `.junie/mcp/mcp.json`. Keep existing servers. For a store-specific connection, replace the Store URL with `https://mcp.tanqory.com/stores/<handle>`.

Use `/mcp` to inspect the status. If authorization is required, run `/mcp authorize tanqory-store` while idle, complete the normal Tanqory sign-in, and review the requested store and scopes. The Partners server requires access to a Tanqory partner organization. Junie discovers the Official MCP Registry when adding a server from scratch; Tanqory's published names are `com.tanqory.mcp/store` and `com.tanqory.mcp/partners`.

[Official Junie configuration and OAuth instructions](https://junie.jetbrains.com/docs/junie-cli-mcp-configuration.html).

## JetBrains AI Assistant

AI Assistant supports HTTP and local stdio MCP configurations. Its HTTP transport support alone does not establish an interactive OAuth flow in every installed version. If the client cannot complete Tanqory OAuth directly, use the stdio OAuth bridge in [clients/jetbrains-ai-assistant.mcp.json](clients/jetbrains-ai-assistant.mcp.json): Settings → Tools → AI Assistant → Model Context Protocol (MCP) → Add, then paste the JSON.

The pinned third-party `mcp-remote@0.18.3` package runs locally through `npx`; Node.js/npm and a browser on the same machine are required. It connects to Tanqory through OAuth and stores its connection credentials locally. Review the package before running it. Do not paste a merchant bearer token into the shared configuration. The bridge is a separate open-source dependency, not a Tanqory service implementation.

[Official AI Assistant configuration instructions](https://www.jetbrains.com/help/ai-assistant/mcp.html) · [mcp-remote source](https://github.com/punkpeye/mcp-remote).

## Qualification

These configurations follow the current client documentation. Authenticated Junie and AI Assistant execution has not been qualified. Review the actual consent; configuration installation does not grant access, and no automatic tool approval is configured.
