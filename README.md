# Tanqory Store and Partners MCP servers

**Tanqory Store** is a remote MCP server for managing products, orders and themes in one store. **Tanqory Partners** is a separate MCP server for development stores and theme reviews. Tanqory hosts both Model Context Protocol (MCP) servers. This repository provides client configurations and plugins. The server implementation runs on Tanqory’s infrastructure.

**Claude plugins** · [Find Tanqory in Community](https://claude.ai/plugins/all?filter=community&q=Tanqory) · [Open Store](https://claude.ai/plugins/id/9dca08aa-dfcb-4da5-afda-ce2a82d03bdf%40anthropic-plugin-directory?via=directory) · [Open Partners](https://claude.ai/plugins/id/538566f8-ab0b-489c-93b2-11edeec4240f%40anthropic-plugin-directory?via=directory) · [Help with setup](PLUGINS.md#claude)

[Install from Anthropic Directory in Claude Code](PLUGINS.md#install-directly-from-anthropic-directory) · [Add the Tanqory marketplace in Claude](PLUGINS.md#if-search-does-not-show-tanqory)

[Set up Store](#set-up-the-tanqory-store-mcp-server) · [Set up Partners](#set-up-the-tanqory-partners-mcp-server) · [Find a connector](#find-a-connector) · [Choose your client](#client-setup) · [Download plugin bundles](https://github.com/tanqory/mcp-connectors/releases/tag/plugins-v1.1.2)

[ตัวอย่างการใช้งานภาษาไทย](WORKFLOWS.th.md)

## Try a commerce workflow

[Store workflows](plugins/tanqory-store/README.md#workflows-in-130) cover store plans, merchandise, draft design, site migration, search, campaigns, sales and conversion. [Partners workflows](plugins/tanqory-partners/README.md#workflows-in-130) cover development stores, version comparisons, checks, releases and handoff. [Local helpers](clients/workflows/README.md) include a URL crawler and a local page editor. [Review and save revisions](clients/workflows/README.md#revise-imported-pages) to previously imported hidden pages in a store or an authorized Partners development store. The separate importer uses Store OAuth and asks before saving each change. [Edit a draft or move a site in Thai](WORKFLOWS.th.md).

[Open an AI draft in your browser](clients/workflows/PREVIEW.md) to edit supported text, review the differences and save the draft. Store and Partners development stores use the same local helper with a separate Store authorization.

## Install from Tanqory

Choose a service first. Store uses one shop. Partners uses a partner organization. Each requires separate consent. These are direct installation options from Tanqory. Search results in each vendor’s catalog may differ.

| Client | Tanqory Store | Tanqory Partners |
| --- | --- | --- |
| OpenAI | [Store plugin for Codex](CODEX.md#install-from-the-tanqory-marketplace) | [Partners plugin for Codex](CODEX.md#install-from-the-tanqory-marketplace) |
| Claude | [Tanqory Store](https://claude.ai/plugins/id/9dca08aa-dfcb-4da5-afda-ce2a82d03bdf%40anthropic-plugin-directory?via=directory) | [Tanqory Partners](https://claude.ai/plugins/id/538566f8-ab0b-489c-93b2-11edeec4240f%40anthropic-plugin-directory?via=directory) |
| Perplexity Computer | [Import Store](PLUGINS.md#perplexity-computer) | [Import Partners](PLUGINS.md#perplexity-computer) |
| Google | [Gemini CLI](PLUGINS.md#gemini-cli) or [Antigravity](PLUGINS.md#google-antigravity) | [Gemini CLI](PLUGINS.md#gemini-cli) or [Antigravity](PLUGINS.md#google-antigravity) |
| Cursor | [Store plugin or MCP](PLUGINS.md#cursor) | [Partners plugin or MCP](PLUGINS.md#cursor) |
| GitHub Copilot | [Store plugin](PLUGINS.md#github-copilot-app) | [Partners plugin](PLUGINS.md#github-copilot-app) |
| Microsoft VS Code | [Store plugin](PLUGINS.md#vs-code) or [MCP manifest](registry/store.server.json) | [Partners plugin](PLUGINS.md#vs-code) or [MCP manifest](registry/partners.server.json) |
| AWS Kiro | [Store Power](https://github.com/tanqory/kiro-tanqory-store) | [Partners Power](https://github.com/tanqory/kiro-tanqory-partners) |
| Slackbot | [Store setup for admins](SLACK.md#administrator-setup-and-test-status) · testing only | [Partners setup for admins](SLACK.md#administrator-setup-and-test-status) · testing only |
| Mistral Studio | [Connect Store directly](MISTRAL.md#store) | [Connect Partners directly](MISTRAL.md#partners) |
| Mistral Vibe Code | [Store plugin](PLUGINS.md#mistral-vibe-code) or [MCP](PLUGINS.md#add-mcp-only) | [Partners plugin](PLUGINS.md#mistral-vibe-code) or [MCP](PLUGINS.md#add-mcp-only) |

For custom MCP connections, use the Store or Partners URL below. Install each service once per client. A VS Code plugin does not enroll a Microsoft 365 tenant. Kiro Powers are distributed separately from AWS Marketplace.

## Set up the Tanqory Store MCP server

1. In an MCP client that supports Streamable HTTP and OAuth 2.1, add a remote server named `tanqory-store` with the URL `https://mcp.tanqory.com`. No local server installation is required.
2. Connect and sign in to Tanqory. Select one store, review the requested permissions and approve the connection.
3. To check the connection, use `get_shop` with the `read_products` scope and confirm the store name.

In Claude Code, run this command for step 1, then open `/mcp` to authenticate.

```sh
claude mcp add --transport http tanqory-store https://mcp.tanqory.com
```

## Set up the Tanqory Partners MCP server

1. In an MCP client that supports Streamable HTTP and OAuth 2.1, add a separate server named `tanqory-partners` with the URL `https://mcp.tanqory.com/partners`.
2. Sign in with your Tanqory partner account. Review the `partners` scope before connecting. Your roles determine which organizations you can access. The connection can cover multiple organizations.
3. Ask the client to list your organizations using only `partner_organizations`. Check the organization before continuing. Review any proposed changes separately before approving them.

In Claude Code, run this command for step 1, then open `/mcp` to authenticate.

```sh
claude mcp add --transport http tanqory-partners https://mcp.tanqory.com/partners
```

## Choose a server

Use one connection per store. Keep your Partners connection separate from your store connections.

| Server | Streamable HTTP endpoint | Use |
| --- | --- | --- |
| Store | https://mcp.tanqory.com | Select one store during OAuth |
| Store by handle | `https://mcp.tanqory.com/stores/<handle>` | One named connection per store |
| Partners | https://mcp.tanqory.com/partners | Partner account, scope `partners` |

Read [connection instructions](https://docs.tanqory.com/connectors/) and the [tool catalog](https://docs.tanqory.com/connectors/tools/). Access depends on your role and the permissions you approve. Check the target store or organization and the proposed action before confirming any change. Some tools, such as model-backed generation, may incur charges under your Tanqory plan.

## Find a connector

[Find Tanqory in more directories](DIRECTORIES.md) for direct links to Store and Partners, including the Official MCP Registry, Gemini CLI and Stork.

| Directory | Store | Partners |
| --- | --- | --- |
| Claude Directory | [Tanqory Store](https://claude.ai/directory/tanqory-store) | [Tanqory Partners](https://claude.ai/directory/tanqory-partners) |
| Glama | [Store](https://glama.ai/mcp/connectors/com.tanqory.mcp/store) | [Partners](https://glama.ai/mcp/connectors/com.tanqory.mcp/partners) |
| LobeHub | [Store](https://lobehub.com/mcp/tanqory-mcp-store) | [Partners](https://lobehub.com/mcp/tanqory-mcp-partners) |
| MCP Harbor | [Store](https://mcpharbor.app/tools/registry-com-tanqory-mcp-store/) | [Partners](https://mcpharbor.app/tools/registry-com-tanqory-mcp-partners/) |
| mcpHQ | [Store](https://mcphq.org/servers/tanqory-store/) | [Partners](https://mcphq.org/servers/tanqory-partners/) |
| ClawHub / OpenClaw | [Store](https://clawhub.ai/tanqory/plugins/tanqory-store) | [Partners](https://clawhub.ai/tanqory/plugins/tanqory-partners) |

In Claude, check that **TANQORY PTE. LTD.** is the publisher and review the permissions before connecting. If you need skills as well, use the [Claude plugin setup](PLUGINS.md#claude) for the same service. Use one connection per account.

## Client setup

[Install a plugin](PLUGINS.md) for VS Code, Claude Code, [GitHub Copilot app](PLUGINS.md#github-copilot-app), GitHub Copilot CLI, [Google Antigravity](PLUGINS.md#google-antigravity), Codex CLI or [Factory Droid](PLUGINS.md#factory-droid). You can also use a [Qwen Code extension](QWEN.md#install-a-project-extension) or add a [Cursor connection](PLUGINS.md#cursor). Choose one setup method per connector.

- **LM Studio**, **LibreChat** and **Open WebUI** — use the [remote OAuth client setup](REMOTE_CLIENTS.md). LibreChat also supports deploying the portable Store and Partners plugins together with their workflow skills.
- **Agent Skills CLI** — install a [Store or Partners workflow](PLUGINS.md#agent-skills-cli) directly into supported coding agents, alongside a configured MCP connection.
- **Grok Build** — use the [Tanqory marketplace or direct package install](PLUGINS.md#grok-build) for either workflow and matching MCP server.
- **OpenClaw** — see the [native MCP OAuth setup and bundle instructions](OPENCLAW.md) for a first read with an explicit tool filter.
- **Docker MCP Toolkit** — use the [local profile definitions and installation guide](DOCKER.md) for either service.
- **Raycast** — follow [native HTTP and Dynamic OAuth setup](RAYCAST.md) to add Store or Partners directly.

- ChatGPT, Perplexity and Mistral support custom connections on eligible plans. Add the URL for the service you need, complete OAuth and check the requested permissions.
- Claude Code: follow the setup steps for [Store](#set-up-the-tanqory-store-mcp-server) or [Partners](#set-up-the-tanqory-partners-mcp-server), or use the [configuration for both servers](clients/claude-code.mcp.json).
- **VS Code (editor-managed)** — Open [Tanqory Store](https://vscode.dev/redirect?url=vscode%3Amcp%2Finstall%3F%257B%2522name%2522%253A%2522tanqory-store%2522%252C%2522type%2522%253A%2522http%2522%252C%2522url%2522%253A%2522https%253A%252F%252Fmcp.tanqory.com%2522%257D) or [Tanqory Partners](https://vscode.dev/redirect?url=vscode%3Amcp%2Finstall%3F%257B%2522name%2522%253A%2522tanqory-partners%2522%252C%2522type%2522%253A%2522http%2522%252C%2522url%2522%253A%2522https%253A%252F%252Fmcp.tanqory.com%252Fpartners%2522%257D) to review the server before installing. For manual setup, use the [VS Code configuration](clients/vscode.mcp.json). Check the requested permissions when you sign in with Tanqory.
- **GitHub Copilot (native)** — Merge the server you need from the [Copilot configuration](clients/copilot.mcp-config.json) into `~/.copilot/mcp-config.json` or a trusted workspace’s `.mcp.json`. The template exposes all tools allowed by your grant.
- **Codex CLI** — Follow the [Codex setup guide](CODEX.md). The starter configuration limits available tools to reading shop details or listing partner organizations. Check the requested OAuth permissions separately.
- **Cursor** — Add [Tanqory Store](https://cursor.com/install-mcp?name=tanqory-store&config=eyJ1cmwiOiJodHRwczovL21jcC50YW5xb3J5LmNvbSJ9) or [Tanqory Partners](https://cursor.com/install-mcp?name=tanqory-partners&config=eyJ1cmwiOiJodHRwczovL21jcC50YW5xb3J5LmNvbS9wYXJ0bmVycyJ9). Cursor will show the server name and URL. Review the permissions during OAuth. For manual setup, copy just the connection you need from [the Cursor configuration](clients/cursor.mcp.json). The install links set up the URL only. For a plugin with a workflow skill, see [Cursor plugin setup](PLUGINS.md#cursor).
- **Gemini CLI** — Review the [extension manifest](gemini-extension.json). Run `gemini extensions install https://github.com/tanqory/mcp-connectors` once for both servers. Restart Gemini CLI and run `/mcp list`. Sign in only for the service you want to use with `/mcp auth tanqory-store` or `/mcp auth tanqory-partners`. Check the requested access before approving.
- **Google Antigravity** — Choose [Store](plugins/tanqory-store) or [Partners](plugins/tanqory-partners). Each plugin includes its own Antigravity manifest and MCP configuration. For manual setup, copy the entry you need from [the configuration file](clients/antigravity.mcp_config.json) into the MCP settings in Customizations. Use one setup method per connection.
- Devin CLI / Devin Local: follow [Devin setup](DEVIN.md) and copy only the required entry from `clients/devin.mcp_config.json`. Check the actual consent screen. Devin CLI 3000.17.16 requested additional permissions in a Store test. Cancel if the request exceeds the access you intend to grant.
- OpenCode V2: see the [OpenCode setup and bounded native qualification](OPENCODE.md). Merge `clients/opencode.json` into `opencode.json` or `opencode.jsonc`; server names live under `mcp.servers`. Official2.5.1 completed approved Example OAuth and one native `get_shop` read using a local deterministic model fixture. Partners and other tools remain unqualified.
- AWS Kiro: choose a [Store or Partners Power](powers/README.md) or use [Kiro setup](KIRO.md) with `clients/kiro.mcp.json`. The starter configuration requests product, inventory and theme reads; it does not enable automatic tool approval.
- Zed: merge `clients/zed.settings.json` into the settings opened by `zed: open settings file`, or use AI → MCP Servers → Add Remote Server. Zed uses `context_servers` and starts OAuth when no Authorization header is supplied. Review the requested scopes; authenticated Tanqory calls in Zed are not yet qualified. The official registry is the preferred distribution route as Zed plans to deprecate MCP server extensions.
- For Cline CLI, merge the server you need from [the Cline configuration](clients/cline.mcp.json), then run `cline mcp` and select **Authorize OAuth**. Keep `autoApprove` empty. For Partners, you can instead run `cline mcp install tanqory-partners --transport http https://mcp.tanqory.com/partners`.
- Qwen Code: use the [Qwen setup guide](QWEN.md). Merge `clients/qwen.settings.json` into the project `.qwen/settings.json` or the settings file opened by Qwen. HTTP uses `httpUrl`; OAuth is enabled with explicit starter read scopes, and `trust` remains false. Authenticate from `/mcp` and review the selected store and scopes. The public extension can also be installed through the native extension installer.
- goose: follow [Goose setup](GOOSE.md) before enabling `clients/goose.config.yaml`. In Goose1.63.0, explicit narrow scopes require a dedicated public `client_id`; the template stays disabled until configured. Official native OAuth and one Example `get_shop` read passed with a local deterministic model fixture. Partners and other tools remain unqualified; no client secret or bearer token is bundled.
- Replit Agent: use the [Tanqory install links and setup](REPLIT.md), or add a custom personal MCP server from Integrations. Replit guides you through OAuth; authenticated Replit runtime remains unqualified.
- Factory Droid: see [Factory setup and bounded native retest](FACTORY.md). Use `clients/factory.mcp.json` with explicit starter read scopes. Official1.33.0 completed native Example OAuth and an exact one-`get_shop` retest with a local deterministic fixture; prior fixture repetition is documented separately. Partners and other tools remain unqualified.
- Kilo: use [Kilo setup](KILO.md) and `clients/kilo.json`; authenticate with `kilo mcp auth tanqory-store`. Inspect actual consent: CLI 7.8.40 requested broader scopes than the configured starter scopes. Authenticated Kilo execution remains unqualified.
- JetBrains Junie / AI Assistant: see [JetBrains setup](JETBRAINS.md). Junie supports native remote OAuth; the AI Assistant configuration offers a pinned local OAuth bridge when its installed HTTP client cannot complete sign-in. Native authenticated execution remains unqualified.
- Slackbot MCP Client: see [Slack setup](SLACK.md) and `clients/slack.app-manifest.json`. The reference app uses native DCR and only the `mcp:connect` Slack scope. Native validation, isolated QA installation and OAuth tool snapshots have passed; Slackbot invocation, public distribution and Marketplace review remain pending.
- Raycast: [Model Context Protocol Registry](https://www.raycast.com/raycast/model-context-protocol-registry) lists both services under Official MCP Servers. Use Search Servers inside the extension and search for `Tanqory`. The tested local distribution connects directly over HTTP with dynamic OAuth. Provider review and public Store distribution are pending.
- Portable plugins: `plugins/tanqory-store` and `plugins/tanqory-partners` each package one server. The root portable plugin contains both; OpenAI public submissions use the separate single-server packages.

Configuration syntax and protocol compatibility are separate from authenticated runtime testing. Registry and application outcomes are recorded below; they do not establish universal client compatibility or certification. Authenticated tool calls must be verified in each client. Browser-only clients need a backend MCP connection because the hosted MCP endpoints do not enable cross-origin browser calls.

Current configuration references: [Copilot](https://code.visualstudio.com/docs/agents/reference/mcp-configuration), [Antigravity](https://antigravity.google/docs/mcp/), [Devin](https://docs.devin.ai/cli/extensibility/mcp/configuration), [OpenCode](https://opencode.ai/docs/mcp-servers/), [Zed](https://zed.dev/docs/ai/mcp), [Zed registry transition](https://zed.dev/docs/extensions/mcp-extensions), [Cline](https://docs.cline.bot/mcp/mcp-overview), [Qwen Code](https://github.com/QwenLM/qwen-code/blob/main/docs/users/features/mcp.md), and [goose](https://github.com/aaif-goose/goose/blob/main/documentation/docs/getting-started/using-extensions.md).

## Continue

In your workspace, create the folder `.continue/mcpServers/`. Copy one or both of these files into it, keeping each server in its own file.

- [tanqory-store.yaml](clients/continue/.continue/mcpServers/tanqory-store.yaml) for one store selected during sign-in.
- [tanqory-partners.yaml](clients/continue/.continue/mcpServers/tanqory-partners.yaml) for partner organizations and theme review.

Use Agent mode and review each OAuth request separately. See [Continue’s MCP configuration guide](https://docs.continue.dev/customize/deep-dives/mcp). Both files passed the standalone block schema in `@continuedev/config-yaml` 1.42.0. OAuth and tool calls in Continue remain untested.

## Publisher and support

Tanqory Inc. is the global contracting entity. Its parent is TANQORY PTE. LTD. See [company governance](https://tanqory.com/investors/governance).

For help with Tanqory Store or Tanqory Partners, email [support@tanqory.com](mailto:support@tanqory.com). Include the client name and the error message. Omit access tokens, passwords and customer data.

[Privacy](https://tanqory.com/legal/privacy) · [Terms](https://tanqory.com/legal/terms) · [Support](https://tanqory.com/contact) · [Status](https://status.tanqory.com)

## Connection checks and listing status (14 December 2026)

See the [reviewer test plan](REVIEW_TEST_PLAN.md) for proposed checks and the limits of these results.

In Claude web, store-scoped OAuth discovery returned 68 tools, 4 prompts and 10 resources. An isolated synthetic DRAFT product was created only after its preview was approved, and the actual server read-back confirmed its persisted DRAFT state. Store identity, populated product search, product details, no-match search and collection listing were exercised. These checks do not establish all-tool coverage or compatibility in other clients. Cursor received the publisher application. For direct installation, see [Cursor setup](PLUGINS.md#cursor).

Additional read-only Claude checks exercised stock levels, location listing, a missing product, theme listing, content listing, online-store status and selling-readiness checks. Expanded server responses confirmed zero stock for the synthetic fixture, a null missing-product result and six themes separated into live/draft roles. No additional records were created or published.

The [Official MCP Registry](https://registry.modelcontextprotocol.io/v0.1/servers?search=com.tanqory.mcp&version=latest) lists [Tanqory Store](registry/store.server.json) (`com.tanqory.mcp/store`) and [Tanqory Partners](registry/partners.server.json) (`com.tanqory.mcp/partners`) version 1.0.2 as active. Each entry points to the [connection guide](https://docs.tanqory.com/connectors/) and the original Tanqory icon. DNS verification uses `mcp.tanqory.com`; the registry contains public connection metadata. This is separate from provider directory approval and does not certify all tools or clients.

Open [Tanqory in the Gemini CLI extension directory](https://geminicli.com/extensions/?name=tanqorymcp-connectors) or search for `tanqory`. The extension contains both servers. Gemini CLI 0.73.0 completed two read checks with Tanqory OAuth.

- **Store** — With extension 1.0.1, the CLI discovered 68 tools, four prompts and ten resources in the Example test store. The `get_shop` call returned the expected store identity.
- **Partners** — In a separate CLI profile configured directly for the hosted Partners URL, we allowed only `partner_organizations`. One call returned the accessible organizations.

A local deterministic model selected the calls. The CLI executed them against the hosted Tanqory servers. These checks cover the two reads only. We did not test the hosted Gemini model or the Gemini web app.

Google confirmed receipt of separate Antigravity Marketplace interest forms for Store and Partners. Both plugin packages passed the Antigravity CLI validator. The standalone Partners package passed strict validation with one MCP server. Directory publication and authenticated calls in Antigravity remain unverified.

On 12 December 2026, Cline CLI 3.0.76 installed Store and completed OAuth in an isolated profile. It discovered 68 tools and ran two approved reads on the synthetic Example store, `get_shop` and `search_products` with a title filter and `first: 1`. A deterministic local fixture selected the calls. Automatic approval was off.

On 14 December 2026, Cline CLI 3.0.76 installed Partners in a separate profile with no warnings. We have not tested Partners sign-in or tool calls in Cline, or either connector in the IDE extension. Both marketplace submissions await review ([Store #697](https://github.com/cline/marketplace/pull/697), [Partners #715](https://github.com/cline/marketplace/pull/715)).

MCPBundles lists [Store](https://www.mcpbundles.com/skills/tanqory-mcp-d391e0f13e) and [Partners](https://www.mcpbundles.com/skills/tanqory-mcp-33aaf3059c) with verified maintainer ownership. Both require OAuth.

On 14 December 2026, LobeHub showed 62 tools for Store (listing 1.0.2) and nine for Partners (listing 1.0.1). Both listings showed B / Good. The Store inventory is a snapshot of a profile with product, inventory and theme read permissions. Actual access varies by role and scope. These checks cover directory metadata only.

The official Linux Docker MCP Gateway completed OAuth and bounded read checks for both servers on 12 December at 14:02 UTC. Store discovery returned 27 Tanqory tools for three read scopes; store identity and the existing DRAFT product were read successfully, and ungranted order tools were absent. Partners discovery returned nine tools and its organization read succeeded. The [Docker catalog PR](https://github.com/docker/mcp-registry/pull/8708) is ready for review. Earlier runs observed transient backend failures; the current pass does not establish all-tool coverage or uptime certification.

On 28 December 2026, the [Vibe MCP setup](PLUGINS.md#add-mcp-only) produced the two expected profiles in a clean Vibe 3.2.7 configuration. The 1.3.0 plugin installer also installed both packages separately. A test harness used their server URLs, Vibe’s OAuth and HTTP components, explicit scopes and in-memory credential storage. It discovered 78 Store tools and nine Partners tools. The MCP calls to `get_shop` and `partner_organizations` returned the expected test data. The test did not use a model or the interactive chat interface.

In [Mistral Studio](MISTRAL.md), the private connectors showed 78 Store tools with three read scopes and nine Partners tools on 28 December 2026. Both saved profiles reached the appropriate consent page through Studio's connection flow. A new Store configuration preselected all 37 advertised scopes. Select the read scopes explicitly. Partners detected its own resource with the single partners scope. The separate Debugger required an explicit resource and limited scopes. These checks do not establish public Marketplace availability.

MCPServers.org lists both [Store](https://mcpservers.org/servers/docs-tanqory-com-connectors) and [Partners](https://mcpservers.org/servers/github-com-tanqory-mcp-connectors-tree-main-plugins-tanqory-partners). Glama imported both [Store](https://glama.ai/mcp/connectors/com.tanqory.mcp/store) and [Partners](https://glama.ai/mcp/connectors/com.tanqory.mcp/partners) from the Official MCP Registry. Both original Glama listings have been claimed through publisher-domain verification, with public first-party publisher profiles. Explicitly authorized OAuth test profiles passed health checks on 13 December (Bangkok), and both public pages showed Healthy. Prior failed checks remain in the history; this does not certify long-term uptime, token refresh or every tool.

Raycast 2.16.2 completed native OAuth for the approved Example test store and Tanqory partner account. Store discovery returned 68 tools and its native `Get store details` call returned Example / THB / Asia/Bangkok. Partners discovery returned nine tools and its native organization-list call returned TANQORY INC. No data was modified. The production distribution was rebuilt after stopping the development watcher and both catalog entries, direct HTTP details and original icons were inspected in the app. The current [Raycast registry PR #35522](https://github.com/raycast/extensions/pull/35522) replaces closed PR #34991 and awaits provider review and publication to the Raycast Store.

Both mcpHQ listings were confirmed public on 19 December 2026. The [jaw9c directory submission #4567](https://github.com/jaw9c/awesome-remote-mcp-servers/pull/4567) includes the updated installation link format and awaits maintainer review.

The official Mistral Integration Partners form accepted the Tanqory Store/Partners proposal. This is a proposal receipt, separate from curated directory approval and the bounded native Debugger results above.
