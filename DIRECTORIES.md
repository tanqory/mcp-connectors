# Find Tanqory in your MCP client

Choose **Store** to work with one shop or **Partners** to work with development stores and theme versions. Each uses its own OAuth connection. Review the requested access before approving. If your client requests more access than you want to give, cancel the connection.

## Connect directly

[Install a plugin](PLUGINS.md) for VS Code, Claude Code, GitHub Copilot CLI or Codex CLI, or add a [Cursor connection](PLUGINS.md#cursor). You can also [download the plugin bundles](PLUGINS.md#download-the-plugin-bundles). Choose one setup method per connector.

| Client | Where to start |
| --- | --- |
| Claude plugins | [Search Community](https://claude.ai/plugins/all?filter=community&q=Tanqory) or open [Tanqory Store](https://claude.ai/plugins/id/9dca08aa-dfcb-4da5-afda-ce2a82d03bdf%40anthropic-plugin-directory?via=directory) and [Tanqory Partners](https://claude.ai/plugins/id/538566f8-ab0b-489c-93b2-11edeec4240f%40anthropic-plugin-directory?via=directory) directly. Look for `tanqory/mcp-connectors`. [Setup and workspace access](PLUGINS.md#claude). |
| Claude MCP | [Tanqory Store](https://claude.ai/directory/tanqory-store) and [Tanqory Partners](https://claude.ai/directory/tanqory-partners) by TANQORY PTE. LTD. Choose one connection for each account. |
| Claude Code | [Install from the Tanqory marketplace](PLUGINS.md#claude-code) and check the server in `/mcp`. |
| GitHub Copilot app | [Add the Tanqory catalog](PLUGINS.md#github-copilot-app) under Customize and browse for the plugin. |
| Google Antigravity | [Install the local package](PLUGINS.md#google-antigravity) for your account. |
| GitHub Copilot CLI | [Add the Tanqory marketplace](PLUGINS.md#github-copilot-cli) to install Store or Partners. This option works independently of a curated listing. |
| Factory Droid | [Register a local marketplace](PLUGINS.md#factory-droid) and choose the plugin for your account. |
| Kiro | Import [Store](https://github.com/tanqory/kiro-tanqory-store) or [Partners](https://github.com/tanqory/kiro-tanqory-partners) from GitHub, or [install a local Power](powers/README.md). |
| Qwen Code | [Install a project extension](QWEN.md#install-a-project-extension) for the selected workspace. |
| Codex CLI | [Configure either connector](CODEX.md) with a single read tool per connection. |
| Cursor | Add [Store](https://cursor.com/install-mcp?name=tanqory-store&config=eyJ1cmwiOiJodHRwczovL21jcC50YW5xb3J5LmNvbSJ9) or [Partners](https://cursor.com/install-mcp?name=tanqory-partners&config=eyJ1cmwiOiJodHRwczovL21jcC50YW5xb3J5LmNvbS9wYXJ0bmVycyJ9) directly. The hosted Store registration now accepts its full advertised scope list; a new native Cursor consent check is pending. Review the server URL and requested access before connecting. |
| Gemini CLI | Open the [Tanqory extension](https://geminicli.com/extensions/?name=tanqorymcp-connectors) or search the directory for `tanqory`. The `@tanqory/mcp-connectors` extension contains both servers. |
| VS Code | If Tanqory is missing from the gallery and your organization permits local manifests, download the raw JSON for [Store](registry/store.server.json) or [Partners](registry/partners.server.json). In the Command Palette, run [MCP: Install Server from Manifest](https://code.visualstudio.com/docs/agents/reference/mcp-configuration), select one file and review the destination. If asked for a store handle, enter the part before `.mytanqory.com`. |
| Zed | In [Settings → AI → MCP Servers](https://zed.dev/docs/ai/mcp), select **Add Remote Server** and enter the matching URL below. You can also use the [Zed settings example](clients/zed.settings.json). Choose one method per server to avoid duplicates. |
| OpenClaw | Install [Store](https://clawhub.ai/tanqory/plugins/tanqory-store) or [Partners](https://clawhub.ai/tanqory/plugins/tanqory-partners) from ClawHub. See the [scoped setup guide](OPENCLAW.md). |
| Docker MCP Toolkit | [Add a local remote OAuth server definition](DOCKER.md) to the matching profile. |
| Raycast | [Use Install MCP Server](RAYCAST.md) for Store or Partners with Dynamic OAuth. |
| Grok Build | [Add the first-party Tanqory marketplace or install directly](PLUGINS.md#grok-build) for either service. |
| Other MCP clients | Choose the matching [client setup](README.md#client-setup) or copy one of the URLs below. |

| Account | Streamable HTTP URL | First read to try |
| --- | --- | --- |
| Merchant | `https://mcp.tanqory.com` | Ask for the name of the connected store. |
| Partner | `https://mcp.tanqory.com/partners` | Ask which partner organizations you can access. |

## Directory listings

Search for `Tanqory` first. If a client asks for the exact registry name, use `com.tanqory.mcp/store` for a merchant account or `com.tanqory.mcp/partners` for a partner account. These are the names to enter in AgentCaliper.

These pages list Tanqory connectors. A directory can show a listing before it tests the connection. Both servers require OAuth, even if a directory says “No auth”. Sign in through Tanqory when your client prompts you. If a directory shows a URL containing `{handle}` or `<handle>`, replace the placeholder with your store handle or use the Store URL above to choose a store during sign-in. Check the URL against the table above and use the [setup guide](https://docs.tanqory.com/connectors/) if your client needs manual configuration.

| Directory | Merchant | Partner |
| --- | --- | --- |
| Official MCP Registry (JSON) | [Store](https://registry.modelcontextprotocol.io/v0.1/servers?search=com.tanqory.mcp/store&version=latest) | [Partners](https://registry.modelcontextprotocol.io/v0.1/servers?search=com.tanqory.mcp/partners&version=latest) |
| AgentCaliper | [Store](https://agentcaliper.com/registry/com.tanqory.mcp/store) | [Partners](https://agentcaliper.com/registry/com.tanqory.mcp/partners) |
| AI Models Info | [Store](https://ai.tn/mcp/com-tanqory-mcp--store) | [Partners](https://ai.tn/mcp/com-tanqory-mcp--partners) |
| AllMCPs | — | [Partners](https://allmcps.com/mcp/tanqory-partners) |
| cosmic-mcp | [Store](https://cosmic-mcp.app/servers/com-tanqory-mcp-store) | [Partners](https://cosmic-mcp.app/servers/com-tanqory-mcp-partners) |
| Glama | [Store](https://glama.ai/mcp/connectors/com.tanqory.mcp/store) | [Partners](https://glama.ai/mcp/connectors/com.tanqory.mcp/partners) |
| HOL Registry | [Store](https://hol.org/registry/plugins/com.tanqory.mcp%2Fstore) | [Partners](https://hol.org/registry/plugins/com.tanqory.mcp%2Fpartners) |
| LobeHub | [Store](https://lobehub.com/mcp/tanqory-mcp-store) | [Partners](https://lobehub.com/mcp/tanqory-mcp-partners) |
| MCP Channel | [Store](https://www.mcpchannel.ai/discover/tanqory-store) | [Partners](https://www.mcpchannel.ai/discover/tanqory-partners) |
| mcp.tc | [Store](https://mcp.tc/i/tanqory) | — |
| MCP Harbor | [Store](https://mcpharbor.app/tools/registry-com-tanqory-mcp-store/) | [Partners](https://mcpharbor.app/tools/registry-com-tanqory-mcp-partners/) |
| mcpHQ | [Store](https://mcphq.org/servers/tanqory-store/) | [Partners](https://mcphq.org/servers/tanqory-partners/) |
| ClawHub / OpenClaw | [Store](https://clawhub.ai/tanqory/plugins/tanqory-store) | [Partners](https://clawhub.ai/tanqory/plugins/tanqory-partners) |
| MCP Marketing | [Store](https://mcpmarketing.ai/servers/tanqory-store-mcp) | — |
| MCP Servers Atlas | [Store](https://mcpserversatlas.com/mcp-server/tanqory-store-mcp) | [Partners](https://mcpserversatlas.com/mcp-server/tanqory-partners-mcp) |
| MCP Toplist | [Store](https://mcptoplist.com/server/com.tanqory.mcp%2Fstore) | [Partners](https://mcptoplist.com/server/com.tanqory.mcp%2Fpartners) |
| MCPBundles | [Store](https://www.mcpbundles.com/skills/tanqory-mcp-d391e0f13e) | [Partners](https://www.mcpbundles.com/skills/tanqory-mcp-33aaf3059c) |
| MCPServers.org | [Store](https://mcpservers.org/servers/docs-tanqory-com-connectors) | [Partners](https://mcpservers.org/servers/github-com-tanqory-mcp-connectors-tree-main-plugins-tanqory-partners) |
| mcptry | [Store](https://mcptry.com/servers/com.tanqory.mcp/store) | [Partners](https://mcptry.com/servers/com.tanqory.mcp/partners) |
| ProtocolProbe | [Store](https://protocolprobe.com/mcp/servers/com.tanqory.mcp/store) | [Partners](https://protocolprobe.com/mcp/servers/com.tanqory.mcp/partners) |
| PublicMCPs | [Store](https://publicmcps.com/servers/tanqory-store) | [Partners](https://publicmcps.com/servers/tanqory-partners) |
| Stork.AI | [Store](https://www.stork.ai/mcp/tanqory-store) | [Partners](https://www.stork.ai/mcp/tanqory-partners) |

For the combined Store and Partners package, see [Tanqory MCP on HOL](https://hol.org/registry/plugins/tanqory%2Fmcp-connectors). Check that the publisher is `tanqory` and the repository is `tanqory/mcp-connectors` before installing.

[TensorBlock](https://www.tensorblock.co/mcp/servers/github-tanqory-mcp-connectors-11c06690) lists both services in one profile. Use the direct setup instructions above to connect each one separately.

Links checked on 15 December 2026, with mcpHQ and ClawHub confirmed on 19 December. A dash means we could not verify a searchable entry for that service.

## Workflow skills

Read the public [Store catalog contract skill](https://www.skills.sh/tanqory/mcp-connectors/tanqory-catalog-contract) or [Partners theme review readiness skill](https://www.skills.sh/tanqory/mcp-connectors/tanqory-theme-review-readiness) on skills.sh, or install them from the [Tanqory repository](PLUGINS.md#agent-skills-cli). Each workflow needs the corresponding MCP connection.

## Get help

For help with either connector, contact [Tanqory Support](mailto:support@tanqory.com). Include the client name, which connector you chose and any error message. Remove passwords, tokens and customer data before sending.
