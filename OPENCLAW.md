# Tanqory in OpenClaw

OpenClaw supports remote Streamable HTTP MCP servers with native OAuth. Use an OpenClaw release that supports [native MCP OAuth](https://docs.openclaw.ai/cli/mcp/transports). Authenticated Tanqory calls in OpenClaw remain unqualified.

## Configure a connection

For a personal, single-user gateway, merge the appropriate server definition from [clients/openclaw.json](clients/openclaw.json) into `mcp.servers` in your OpenClaw configuration. Alternatively, register the desired connector from the command line.

Store

```sh
openclaw mcp set tanqory-store '{"url":"https://mcp.tanqory.com","transport":"streamable-http","auth":"oauth","oauth":{"scope":"read_products"},"toolFilter":{"include":["get_shop"]}}'
openclaw mcp login tanqory-store
```

Partners

```sh
openclaw mcp set tanqory-partners '{"url":"https://mcp.tanqory.com/partners","transport":"streamable-http","auth":"oauth","oauth":{"scope":"partners"},"toolFilter":{"include":["partner_organizations"]}}'
openclaw mcp login tanqory-partners
```

Complete browser sign-in with the intended store or Tanqory partner account, and review the requested permission. Each definition exposes one tool for the initial check. Use `openclaw mcp doctor tanqory-store --probe` or `openclaw mcp doctor tanqory-partners --probe` to confirm discovery, then request the matching read in an OpenClaw conversation. See [the MCP registry reference](https://docs.openclaw.ai/cli/mcp/registry).

OpenClaw's default MCP OAuth credentials are shared at the gateway level. In a gateway that serves multiple people, configure personal OAuth before sharing Tanqory tools. Set `oauth.identity` to `per-requester` for the desired server, set `gateway.publicOrigin` to your gateway's external HTTPS origin, and let each requester complete their own sign-in from a private conversation. See [per-requester OAuth](https://docs.openclaw.ai/cli/mcp/transports#oauth-workflow).

## Install the workflow plugin

Choose one of the published ClawHub bundles from the `tanqory` publisher. [Tanqory Store](https://clawhub.ai/tanqory/plugins/tanqory-store) and [Tanqory Partners](https://clawhub.ai/tanqory/plugins/tanqory-partners) both reached publication at version 1.1.2 on 19 December 2026.

```sh
openclaw plugins install clawhub:@tanqory/tanqory-store
openclaw plugins install clawhub:@tanqory/tanqory-partners
```

Alternatively, clone [tanqory/mcp-connectors](https://github.com/tanqory/mcp-connectors), enter its root and install the package you need directly from its repository directory.

```sh
openclaw plugins install ./plugins/tanqory-store
openclaw plugins install ./plugins/tanqory-partners
```

Review the bundle and capabilities during installation. Verify the package with `openclaw plugins inspect tanqory-store` or `openclaw plugins inspect tanqory-partners`. Each includes one MCP server and one workflow skill. Use the native OAuth definition above for the matching server name and check that the gateway uses the intended permissions and tool filter. OpenClaw merges bundle MCP defaults with configured server definitions. See [OpenClaw plugin bundles](https://docs.openclaw.ai/plugins/bundles).
