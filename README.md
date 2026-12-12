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
- VS Code / GitHub Copilot: use `clients/copilot.mcp-config.json` with the native Copilot configuration (`~/.copilot/mcp-config.json` or workspace `.mcp.json`). The older `clients/vscode.mcp.json` is retained for editor-managed Local connections; it is not the native Copilot format.
- Cursor / other MCP clients: see `clients/cursor.mcp.json` and the client's remote MCP configuration instructions.
- Gemini CLI: this repository provides a root `gemini-extension.json` manifest. Install from this repository after reviewing its contents, then authenticate each MCP server.
- Google Antigravity: merge `clients/antigravity.mcp_config.json` into the MCP configuration opened from Customizations. The Store plugin also has an Antigravity manifest and `mcp_config.json` in `plugins/tanqory-store`.
- Devin CLI / Devin Local: merge `clients/devin.mcp_config.json` into `.devin/mcp_config.json` or the user configuration, then run `devin mcp login tanqory-store`. Legacy Windsurf uses its own configuration destination; follow its installed version's instructions.
- OpenCode V2: merge `clients/opencode.json` into `opencode.json` or `opencode.jsonc`; server names live under `mcp.servers`. Use `/mcps` to authenticate. This is not the V1 configuration shape.
- AWS Kiro: see [Kiro setup](KIRO.md) and `clients/kiro.mcp.json`. The starter configuration requests product, inventory and theme reads; it does not enable automatic tool approval.
- Zed: merge `clients/zed.settings.json` into the settings opened by `zed: open settings file`, or use AI → MCP Servers → Add Remote Server. Zed uses `context_servers` and starts OAuth when no Authorization header is supplied. Review the requested scopes; authenticated Tanqory calls in Zed are not yet qualified. The official registry is the preferred distribution route as Zed plans to deprecate MCP server extensions.
- Cline CLI: merge `clients/cline.mcp.json` into the configuration opened by Cline, then use `cline mcp` → Authorize OAuth. Official CLI 3.0.76 completed OAuth and two bounded read tests in Example; see qualification below. The IDE extension remains unqualified. Keep `autoApprove` empty.
- Qwen Code: merge `clients/qwen.settings.json` into the project `.qwen/settings.json` or the settings file opened by Qwen. HTTP uses `httpUrl`; OAuth is enabled with explicit starter read scopes, and `trust` remains false. Authenticate from `/mcp` and review the selected store and scopes.
- goose: merge `clients/goose.config.yaml` into the configuration opened by `goose configure`. Remote entries use `type: streamable_http` and `uri`, with explicit starter read scopes. Current goose supports automatic OAuth client discovery/registration. No client secret or fixed bearer token is bundled.
- Replit Agent: use the [Tanqory install links and setup](REPLIT.md), or add a custom personal MCP server from Integrations. Replit guides you through OAuth; authenticated Replit runtime remains unqualified.
- Factory Droid: use [Factory setup](FACTORY.md) and `clients/factory.mcp.json`; authenticate with `droid mcp auth`. The starter requests read scopes. Authenticated Droid runtime and curated registry listing remain unqualified.
- Kilo: use [Kilo setup](KILO.md) and `clients/kilo.json`; authenticate with `kilo mcp auth tanqory-store`. Inspect actual consent: CLI 7.8.40 requested broader scopes than the configured starter scopes. Authenticated Kilo execution remains unqualified.
- JetBrains Junie / AI Assistant: see [JetBrains setup](JETBRAINS.md). Junie supports native remote OAuth; the AI Assistant configuration offers a pinned local OAuth bridge when its installed HTTP client cannot complete sign-in. Native authenticated execution remains unqualified.
- Slackbot MCP Client: see [Slack setup](SLACK.md) and `clients/slack.app-manifest.json`. The proposed app uses native DCR and only the `mcp:connect` Slack scope; app validation, installation, authenticated runtime and Marketplace review remain pending.
- Portable plugins: `plugins/tanqory-store` and `plugins/tanqory-partners` each package one server. The root portable plugin contains both; OpenAI public submissions use the separate single-server packages.

Configuration syntax and protocol compatibility are separate from authenticated runtime testing. Registry and application outcomes are recorded below; they do not establish universal client compatibility or certification. Authenticated tool calls must be verified in each client. Browser-only clients need a backend MCP connection because the hosted MCP endpoints do not enable cross-origin browser calls.

Current configuration references: [Copilot](https://code.visualstudio.com/docs/agents/reference/mcp-configuration), [Antigravity](https://antigravity.google/docs/mcp/), [Devin](https://docs.devin.ai/cli/extensibility/mcp/configuration), [OpenCode](https://opencode.ai/docs/mcp-servers/), [Zed](https://zed.dev/docs/ai/mcp), [Zed registry transition](https://zed.dev/docs/extensions/mcp-extensions), [Cline](https://docs.cline.bot/mcp/mcp-overview), [Qwen Code](https://github.com/QwenLM/qwen-code/blob/main/docs/users/features/mcp.md), and [goose](https://github.com/aaif-goose/goose/blob/main/documentation/docs/getting-started/using-extensions.md).

## Publisher and support

Tanqory Inc. is the global contracting entity. Its parent is TANQORY PTE. LTD. See [company governance](https://tanqory.com/investors/governance).

[Privacy](https://tanqory.com/legal/privacy) · [Terms](https://tanqory.com/legal/terms) · [Support](https://support.tanqory.com) · [Status](https://status.tanqory.com)

## Qualification status (12 December 2026)

In Claude web, store-scoped OAuth discovery returned68tools,4prompts and10resources. An isolated synthetic DRAFT product was created only after its preview was approved, and the actual server read-back confirmed its persisted DRAFT state. Store identity, populated product search, product details, no-match search and collection listing were exercised. These checks do not establish all-tool coverage or compatibility in other clients. The publisher application has been received by Cursor; review and publication are pending.

Additional read-only Claude checks exercised stock levels, location listing, a missing product, theme listing, content listing, online-store status and selling-readiness checks. Expanded server responses confirmed zero stock for the synthetic fixture, a null missing-product result and six themes separated into live/draft roles. No additional records were created or published.

The Official MCP Registry lists `com.tanqory.mcp/store` and `com.tanqory.mcp/partners` version1.0.1 as active, with the original Tanqory icon. DNS verification uses `mcp.tanqory.com`; the registry contains public connection metadata. This is separate from provider directory approval and does not certify all tools or clients. Gemini CLI's manifest is indexed by GitHub Code Search; gallery appearance is still pending.

The Antigravity Marketplace interest application was submitted and its receipt confirmed. The package passes the official `agy plugin validate` check with zero errors; only documented warnings for files belonging to other clients remain. Antigravity review and authenticated runtime qualification are pending.

Official Cline CLI 3.0.76 completed the exact HTTP installation command and browser OAuth in an isolated configuration, discovered 68 Tanqory tools, and successfully called `get_shop` and a title-filtered `search_products` with `first: 1` against the existing Example fixture. Automatic approval remained disabled and each read was approved. A deterministic model fixture on loopback selected the exact calls; the Cline MCP executor and hosted responses were real. This tests transport and execution, not model reasoning or all-tool coverage. The [Cline catalog PR](https://github.com/cline/marketplace/pull/697) is open for review; its verified flag remains false.

The [Tanqory Store](https://www.mcpbundles.com/skills/tanqory-mcp-d391e0f13e) and [Tanqory Partners](https://www.mcpbundles.com/skills/tanqory-mcp-33aaf3059c) directory pages on MCPBundles are public with verified maintainer ownership and OAuth required. Public tool inventories remain gated by sign-in; no upstream merchant or partner credential was supplied for publication. LobeHub accepted the Store 1.0.1 owner publication; its latest status is `not_validated`, so it is not a live-listing or approval claim.

The official Linux Docker MCP Gateway completed OAuth and bounded read checks for both servers on 12 December at 14:02 UTC. Store discovery returned 27 Tanqory tools for three read scopes; store identity and the existing DRAFT product were read successfully, and ungranted order tools were absent. Partners discovery returned nine tools and its organization read succeeded. The [Docker catalog PR](https://github.com/docker/mcp-registry/pull/8708) is ready for review. Earlier runs observed transient backend failures; the current pass does not establish all-tool coverage or uptime certification.

Mistral Studio registered a Private Tanqory Store connector as Valid with three approved read scopes and 27 tools. Its native Debugger successfully read the Example store and the existing synthetic DRAFT product. The Debugger initially omitted the required OAuth `resource`; a fresh visible authorization request was corrected to the exact Example resource and the same approved read scopes before the native token exchange and tool calls. This is bounded qualification with that correction disclosed, not an unmodified-default Debugger pass or a public Mistral directory listing.

The [Tanqory Store page on mcpservers.org](https://mcpservers.org/servers/docs-tanqory-com-connectors) is public. Glama imported both [Store](https://glama.ai/mcp/connectors/com.tanqory.mcp/store) and [Partners](https://glama.ai/mcp/connectors/com.tanqory.mcp/partners) from the Official MCP Registry. Glama's authenticated health-test profile has not been configured; its health badge currently reports Unhealthy and warns that missing test credentials can cause that result.
