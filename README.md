# Tanqory MCP connectors

Public connection manifests for Tanqory's hosted MCP servers. The hosted service requires OAuth; these files contain no credentials and do not authorize access by themselves.

| Server | Streamable HTTP endpoint | Use |
| --- | --- | --- |
| Store | https://mcp.tanqory.com | Select one store during OAuth |
| Store by handle | https://mcp.tanqory.com/stores/<handle> | One named connection per store |
| Partners | https://mcp.tanqory.com/partners | Partner account, scope `partners` |

Read [connection instructions](https://docs.tanqory.com/connectors/) and the [tool catalog](https://docs.tanqory.com/connectors/tools/). The selected store and approved scopes limit each connection. Read-only users receive read access. State-changing operations have Tanqory's confirmation flow; inspect and approve the actual action before it runs. Some tools, such as model-backed generation, may incur charges under your Tanqory plan.

## Client setup

- Claude / ChatGPT / Perplexity / Mistral: add the server as a custom remote MCP connector and complete OAuth. Choose one store per connection. An account or plan that supports custom connectors is required on the client.
- Claude Code: `claude mcp add --transport http tanqory-store https://mcp.tanqory.com`.
- VS Code / GitHub Copilot: merge the appropriate entries from `clients/vscode.mcp.json` into `.vscode/mcp.json`.
- Cursor / other MCP clients: see `clients/cursor.mcp.json` and the client's remote MCP configuration instructions.
- Gemini CLI: this repository provides a root `gemini-extension.json` manifest. Install from this repository after reviewing its contents, then authenticate each MCP server.
- Portable plugins: `plugins/tanqory-store` and `plugins/tanqory-partners` each package one server. The root portable plugin contains both; OpenAI public submissions use the separate single-server packages.

Configuration syntax and protocol compatibility are separate from authenticated runtime testing. No directory listing, approval, certification, or universal client compatibility is implied by this repository. Authenticated tool calls must be verified in each client. Browser-only clients need a backend MCP connection because the hosted MCP endpoints do not enable cross-origin browser calls.

## Publisher and support

Tanqory Inc. is the global contracting entity. Its parent is TANQORY PTE. LTD. See [company governance](https://tanqory.com/investors/governance).

[Privacy](https://tanqory.com/legal/privacy) · [Terms](https://tanqory.com/legal/terms) · [Support](https://support.tanqory.com) · [Status](https://status.tanqory.com)

## Qualification status (12 December 2026)

In Claude web, store-scoped OAuth discovery returned68tools,4prompts and10resources. An isolated synthetic DRAFT product was created only after its preview was approved, and the actual server read-back confirmed its persisted DRAFT state. Store identity, populated product search, product details, no-match search and collection listing were exercised. These checks do not establish all-tool coverage or compatibility in other clients. The publisher application has been received by Cursor; review and publication are pending.
