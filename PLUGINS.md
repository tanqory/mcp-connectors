# Install a Tanqory plugin

Choose **Store** for one shop or **Partners** for development stores and theme reviews. Use one setup method per connector in each client. Skip the plugin if you have already added the same MCP URL manually.

Version 1.3.0 includes [eight Store workflows](plugins/tanqory-store/README.md#workflows-in-130) and [five Partners workflows](plugins/tanqory-partners/README.md#workflows-in-130). Each uses the permissions already granted for its service. Examples of read-only starting points include the following.


- **Store — Catalog contract audit:** compare a developer's expected product and variant IDs, SKUs, prices, currency and availability with the selected store. Ask the plugin to audit an approved test fixture and report mismatches with evidence. [Workflow](plugins/tanqory-store/skills/tanqory-catalog-contract/SKILL.md) · [Synthetic example](plugins/tanqory-store/skills/tanqory-catalog-contract/references/contract-example.md)
- **Partners — Theme review readiness:** assess a specified theme version against the stored checks, review state and development-store constraints. Ask the plugin to summarize release blockers and the evidence needed before submission. [Workflow](plugins/tanqory-partners/skills/tanqory-theme-review-readiness/SKILL.md) · [Synthetic example](plugins/tanqory-partners/skills/tanqory-theme-review-readiness/references/release-example.md)

These two audits are read-only. Other workflows can propose changes which require approval. Review the requested OAuth scopes and select the intended store or partner organization. The examples contain synthetic data and can be used to examine the expected report before signing in.

The shared source packages from 1.1.1 onward contain only the Claude Directory listing icon to comply with the directory's security scan. The separate [composer branding asset](branding/composer-icon.png) is available for provider-specific upload packages. The [Partners LobeHub manifest](lobehub-partners.plugin.json) is maintained separately from the shared plugin source. Starting with 1.1.2, Claude Code and Cursor use the standard root MCP configuration without an explicit manifest path.

## Download the plugin bundles

- [Tanqory Store 1.3.0 ZIP](https://github.com/tanqory/mcp-connectors/releases/download/plugins-v1.3.0/tanqory-store-plugin-1.3.0.zip)
- [Tanqory Partners 1.3.0 ZIP](https://github.com/tanqory/mcp-connectors/releases/download/plugins-v1.3.0/tanqory-partners-plugin-1.3.0.zip)

The [release page](https://github.com/tanqory/mcp-connectors/releases/tag/plugins-v1.3.0) includes checksums and the [optional migration, diff, undo and plan helpers](clients/workflows/README.md). The [standalone Qwen Code extensions](QWEN.md) have a separate version. These archives contain the original package files, including their manifests, skills and license. For a client that installs from a local folder, extract the selected ZIP to a folder and follow its setup steps below. For a client that installs from a repository marketplace, follow that client’s repository instructions. Sign in to Tanqory and review access when you connect.

[Download the optional Python helpers](https://github.com/tanqory/mcp-connectors/releases/download/workflows-v1.3.1/tanqory-workflows-1.3.1.zip) for planning a catalog, moving site content from a URL into hidden pages, comparing drafts, preparing undo inputs and checking version regressions.

## Try a workflow

- Store — “Plan my store from the supplied products and flag missing shipping or pricing details. Keep the changes for my review.”
- Store — “Use our draft homepage. Compare mobile and desktop and show the exact changes needed to undo the edit.”
- Partners — “Compare my two selected theme versions. Highlight regressions and check whether the newer version is installed in the sandbox.”

In a supported MCP Apps host, a Store screenshot can show a size switcher and Partners can filter checks. Other hosts show the standard tool result. The preview is a capture of a version, so request a fresh one after changes. The Partners connector alone cannot access Store data.

## Claude

[Search for Tanqory in Claude Community](https://claude.ai/plugins/all?filter=community&q=Tanqory) while signed in. Under **More you can add**, look for the source `tanqory/mcp-connectors`. Choose the plugin for your account.

| Plugin | Use it for | First read-only check |
| --- | --- | --- |
| [Tanqory Store](https://claude.ai/plugins/id/9dca08aa-dfcb-4da5-afda-ce2a82d03bdf%40anthropic-plugin-directory?via=directory) | One merchant store | Ask for the connected store name and three product titles. |
| [Tanqory Partners](https://claude.ai/plugins/id/538566f8-ab0b-489c-93b2-11edeec4240f%40anthropic-plugin-directory?via=directory) | Development stores and theme reviews | Ask which partner organizations you can access. |

Select **Add** if available and review the permissions. A custom connector is a connection you added manually. If you only need tools, open the MCP listings for [Tanqory Store](https://claude.ai/directory/tanqory-store) and [Tanqory Partners](https://claude.ai/directory/tanqory-partners) by TANQORY PTE. LTD.

### If search does not show Tanqory

The [Claude Directory](https://claude.ai/directory?q=Tanqory) and the public Marketplace can return different results. If a direct link says **This item isn’t available**, check your workspace. An organization owner controls access to the directory and additional plugin sources.

Where permitted, sync [Tanqory’s public repository](https://github.com/tanqory/mcp-connectors) directly in Claude. This adds a separate source maintained by Tanqory. Its workflows can differ from the Directory edition.

1. Open [Plugins](https://claude.ai/plugins) and choose **Add** → **Add marketplace** → **Add from a repository**.
2. Enter `tanqory/mcp-connectors`, select the repository, review **Sync automatically** and choose **Sync**.
3. Open [From your marketplaces](https://claude.ai/plugins/marketplaces). Select **Add** for **Tanqory Store** or **Tanqory Partners**. Skip this step for a service you already connected.

See [Claude’s guide to plugin sources](https://claude.com/docs/plugins/overview) or [install in Claude Code](#claude-code).

## Perplexity Computer

On [Plugins](https://www.perplexity.ai/plugins), choose **Add custom** → **Import plugin from GitHub**. Paste one folder URL. Each folder includes workflow skills and the corresponding MCP server configuration.

- Store — `https://github.com/tanqory/mcp-connectors/tree/main/plugins/tanqory-store`
- Partners — `https://github.com/tanqory/mcp-connectors/tree/main/plugins/tanqory-partners`

Alternatively, choose **Upload plugin or skill** and select a [portable ZIP](#portable-downloads). Check the imported name, skill and server address before connecting. Follow [Perplexity’s import instructions](https://www.perplexity.ai/help-center/en/articles/2026100802-create-or-upload-a-custom-plugin) for organization permissions. A custom import is available to the importing user or organization.

## Gemini CLI

Find [Tanqory in the Gemini CLI gallery](https://geminicli.com/extensions/?name=tanqorymcp-connectors). Install the combined extension once, or run `gemini extensions update tanqory` if it is already installed.

```sh
gemini extensions install https://github.com/tanqory/mcp-connectors
gemini extensions list
```

Restart Gemini CLI. Version 1.3.0 includes 13 skills. Use `/mcp list` to inspect the servers. Authenticate only the one you intend to use.

- Store — `/mcp auth tanqory-store`. Ask the catalog contract skill to compare a test SKU, price and available stock with your expected values.
- Partners — `/mcp auth tanqory-partners`. Ask the theme review readiness skill to summarize the checks on a specified theme version.

The extension works in Gemini CLI. Gemini web and [Antigravity](#google-antigravity) have separate installation paths.

## Portable downloads

These ZIPs include the Agent Plugins manifest, an MCP configuration, the selected service’s skills, and the license. They contain no credentials. Choose a single service.

- [Tanqory Store 1.3.0 portable ZIP](https://github.com/tanqory/mcp-connectors/releases/download/plugins-v1.3.0/tanqory-store-portable-1.3.0.zip)
- [Tanqory Partners 1.3.0 portable ZIP](https://github.com/tanqory/mcp-connectors/releases/download/plugins-v1.3.0/tanqory-partners-portable-1.3.0.zip)
- [SHA-256 checksums](https://github.com/tanqory/mcp-connectors/releases/download/plugins-v1.3.0/SHA256SUMS.txt)

## Mistral Vibe Code

For the web interface, [connect Store or Partners directly in Mistral Studio](MISTRAL.md).

### Install a plugin with its skill and MCP server

Download [install-vibe.py](https://raw.githubusercontent.com/tanqory/mcp-connectors/main/clients/install-vibe.py), review the script and run one command from the download folder with Python 3.9 or later.

```sh
python3 install-vibe.py both
```

For just one plugin, replace `both` with `store` or `partners`. The [installer](clients/install-vibe.py) checks the published SHA-256 digest, author and endpoint for each 1.3.0 ZIP. It uses `$VIBE_HOME/plugins` or `~/.vibe/plugins` and stops if a destination already exists. No credentials are needed to install the files.

For manual installation, extract a [portable ZIP](#portable-downloads) into a new `tanqory-store` or `tanqory-partners` folder under that plugins directory. Keep `plugin.json`, `mcp.json` and `skills/` immediately inside it.

### Add MCP only

Skip this step if you installed the plugin for the same server. Run either or both commands in a terminal. For manual configuration, merge just the required entries from [the Vibe configuration](clients/vibe.config.toml) into your existing `config.toml`.

```sh
vibe mcp add tanqory-store --url https://mcp.tanqory.com --scope read_products --scope read_inventory --scope read_themes --no-login
vibe mcp add tanqory-partners --url https://mcp.tanqory.com/partners --scope partners --no-login
```

The commands above set explicit OAuth scopes for MCP-only connections. Store requests read access to products, inventory and themes. Partners requests the dedicated `partners` scope, which also supports approved changes within your role. The portable plugin uses client defaults. If the consent page asks for more than you need, cancel and use the scoped MCP configuration in a separate profile.

### Connect and check access

Start a new Vibe session. For plugins, check `/plugins` for Tanqory. Run the login command for the service you added. Review the organization or store and permissions before granting access. Check `/mcp status` before asking for data.

| Service | Login in Vibe | First read | Optional plugin skill |
| --- | --- | --- | --- |
| Store | `/mcp login tanqory-store` | Ask for the selected shop's name and currency. | `/tanqory-store:tanqory-catalog-contract` with a catalog fixture |
| Partners | `/mcp login tanqory-partners` | Ask for the names of your partner organizations. | `/tanqory-partners:tanqory-theme-review-readiness` with a theme version |

If authentication fails, stop before requesting any account data. Vibe local installs and the Studio Marketplace have separate availability. See Mistral's [plugin guide](https://docs.mistral.ai/vibe/code/cli/plugins) and [MCP guide](https://docs.mistral.ai/vibe/code/cli/mcp-servers).

## VS Code

[Install Store](https://vscode.dev/redirect?url=vscode%3A%2F%2Fchat-plugin%2Finstall%3Fsource%3Dtanqory%252Fmcp-connectors%26plugin%3Dtanqory-store) · [Install Partners](https://vscode.dev/redirect?url=vscode%3A%2F%2Fchat-plugin%2Finstall%3Fsource%3Dtanqory%252Fmcp-connectors%26plugin%3Dtanqory-partners) · [Browse the Tanqory marketplace](https://vscode.dev/redirect?url=vscode%3A%2F%2Fchat-plugin%2Fadd-marketplace%3Fref%3Dtanqory%252Fmcp-connectors)

Open a link in desktop VS Code. Review the repository and plugin name before confirming. The browse link registers the marketplace without installing a plugin. These [plugin links](https://code.visualstudio.com/docs/agent-customization/agent-plugins) require `chat.plugins.enabled` and Copilot Agent Host support. If your organization permits direct MCP connections, you can also use the [editor setup](README.md#client-setup).

## Claude Code

### Install directly from Anthropic Directory

Run `/plugin directory` in [Claude Code](https://claude.com/docs/plugins/platform-support) and search for **Tanqory**. In a terminal, use `claude plugin list --available --json` to inspect the available plugin IDs. Both Directory entries were available in a clean Claude Code 2.1.358 profile without adding a marketplace.

For one merchant store, run this command in your terminal.

```sh
claude plugin install tanqory-store@anthropic-plugin-directory
```

For a partner organization and development stores, use this command.

```sh
claude plugin install tanqory-partners@anthropic-plugin-directory
```

Check `claude plugin list` for the enabled version. Open `/mcp` in Claude Code and complete Tanqory sign-in for each service you need. Installation alone grants no access to store or partner data.

### Install from Tanqory’s marketplace

Use this alternative for the expanded catalog. Choose one source per service to avoid connecting the same account twice. In a Claude Code session on version 2.1.275 or later, run **one** of these commands.

**Store**

```text
/plugin install tanqory-store --marketplace tanqory/mcp-connectors
```

**Partners**

```text
/plugin install tanqory-partners --marketplace tanqory/mcp-connectors
```

To install from a terminal, add the marketplace once with `claude plugin marketplace add tanqory/mcp-connectors`. Then run `claude plugin install tanqory-store@tanqory` or `claude plugin install tanqory-partners@tanqory`. Run `claude plugin list` to check the installation. See [Claude Code plugin installation](https://code.claude.com/docs/en/plugins/install).

## GitHub Copilot app

1. Open **Customize** and select marketplace settings beside the marketplace list.
2. Add the repository `tanqory/mcp-connectors` or its URL `https://github.com/tanqory/mcp-connectors`.
3. In **Browse**, search for `tanqory-store` or `tanqory-partners`. Check the source and select **Install** for the connector or local audit skill you need.

This adds [Tanqory’s catalog](.github/plugin/marketplace.json) to your app. Availability depends on your client and organization policy. See [GitHub’s marketplace instructions](https://docs.github.com/en/copilot/how-tos/github-copilot-app/customize-github-copilot-app#adding-a-plugin-marketplace).

## GitHub Copilot CLI

Add the Tanqory marketplace once, then browse its connectors and local audit plugins.

```sh
copilot plugin marketplace add tanqory/mcp-connectors
copilot plugin marketplace browse tanqory
```

Choose `copilot plugin install tanqory-store@tanqory` or `copilot plugin install tanqory-partners@tanqory`. Use `copilot plugin list` to confirm installation and `copilot mcp list` to check the server. This uses the [repository marketplace](https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/plugins-finding-installing) independently of the GitHub MCP Registry.

Two additional Copilot plugins run entirely on developer-supplied local files with Python 3.10 or newer. Install them alongside a connector or use them without a Tanqory session.

- [Store Catalog Audit](copilot-plugins/tanqory-store-catalog-audit/README.md) tests website migrations from two HTML builds and redirect rules. Trace wrong destinations, lost bookmarks and product splits, generate JUnit results and rehearse inventory imports locally. Install with `copilot plugin install tanqory-store-catalog-audit@tanqory`.
- [Partners Theme Diff](copilot-plugins/tanqory-partners-theme-diff/README.md) rehearses a theme upgrade on saved Tanqory pages, tracing app slots, context and retired settings to affected templates and proposing per-file moves. Install with `copilot plugin install tanqory-partners-theme-diff@tanqory`.

## Codex CLI

Add the Tanqory marketplace once with `codex plugin marketplace add tanqory/mcp-connectors`. Then run `codex plugin add tanqory-store@tanqory` or `codex plugin add tanqory-partners@tanqory`. Run `codex plugin list` to confirm installation. The [Codex guide](CODEX.md) also offers a manual setup limited to one tool per connector.

## Grok Build

Add the Tanqory marketplace, then inspect the plugin you want:

```sh
grok plugin marketplace add tanqory/mcp-connectors
```

Use the Plugins or Marketplace tab to inspect the source and components. Choose Store or Partners. To install directly from the repository, use the appropriate source below. Grok requests explicit trust; review the source before choosing to enable it.

```sh
grok plugin install 'tanqory/mcp-connectors#plugins/tanqory-store' --trust
grok plugin install 'tanqory/mcp-connectors#plugins/tanqory-partners' --trust
```

The first-party [Grok marketplace](.grok-plugin/marketplace.json) references the version 1.3.0 plugin folders and their workflow skills. Configure the corresponding MCP connection and check the actual Tanqory OAuth permissions before consenting. The [official Grok marketplace nomination](https://github.com/xai-org/plugin-marketplace/pull/2688) is separate. The native Grok install and OAuth flow have not been verified here. See the [Grok plugin guide](https://github.com/xai-org/grok-build/blob/main/crates/codegen/xai-grok-pager/docs/user-guide/09-plugins.md).

## Factory Droid

Download or clone [this repository](https://github.com/tanqory/mcp-connectors) into a folder named `mcp-connectors`. From that folder, register the local catalog once.

```sh
droid plugin marketplace add "$PWD"
droid plugin marketplace list
```

Use the marketplace name from the first column of the list. With the folder name above, Droid 1.33.0 uses `mcp-connectors`. Choose the plugin you need. User scope applies across projects.

- Store — `droid plugin install tanqory-store@mcp-connectors --scope user`
- Partners — `droid plugin install tanqory-partners@mcp-connectors --scope user`

Check `droid plugin list --scope user` for the enabled plugin. This verifies installation only. The plugins use the server's OAuth defaults. For explicit starter scopes, use the [Factory MCP configuration](FACTORY.md) instead. Review the requested permissions before authorizing access.

## Google Antigravity

Download or clone [the repository](https://github.com/tanqory/mcp-connectors). From its root, choose a command.

- For one shop, run `agy plugin install ./plugins/tanqory-store`.
- For partner organizations, run `agy plugin install ./plugins/tanqory-partners`.

Run `agy plugin list --json` to check the plugin name and enabled state. In version 1.5.30 the Store server appears as `tanqory-store` and the Partners server as `api`. Review the [Antigravity plugin guide](https://antigravity.google/docs/plugins/) and the requested OAuth permissions before connecting. Local installation was tested for both packages. Authenticated reads in Antigravity have yet to be verified.

## Kiro

From the repository root, run `kiro-cli powers install ./powers/tanqory-store` for a shop or `kiro-cli powers install ./powers/tanqory-partners` for partner organizations. See the [Power guide](powers/README.md) for the IDE steps, requested permissions and removal.

## Qwen Code

Choose the [Store or Partners extension](QWEN.md#install-a-project-extension). Each extension includes one remote server and requests its own OAuth scopes. The project installation keeps the extension disabled in other projects on a fresh profile.

## Cursor

For an editor that allows [local plugins](https://cursor.com/docs/plugins), extract the **full** [plugin bundle](#download-the-plugin-bundles) and put the folder containing `.cursor-plugin/plugin.json`, `.mcp.json` and `skills/` in `~/.cursor/plugins/local/tanqory-store/` or `~/.cursor/plugins/local/tanqory-partners/`. Confirm the plugin is listed in the editor after reloading. Use the full bundle for this path. The portable ZIP omits editor-specific files.

For an MCP-only connection, use the links below instead.


Add [Store](https://cursor.com/install-mcp?name=tanqory-store&config=eyJ1cmwiOiJodHRwczovL21jcC50YW5xb3J5LmNvbSJ9) or [Partners](https://cursor.com/install-mcp?name=tanqory-partners&config=eyJ1cmwiOiJodHRwczovL21jcC50YW5xb3J5LmNvbS9wYXJ0bmVycyJ9) as a remote MCP server. Check the name and URL in Cursor. If registration fails, see the [current connection notes](DIRECTORIES.md#connect-directly).

## LibreChat

An operator can deploy either of the existing portable Agent Plugins to a LibreChat instance that supports the experimental Agent Plugins 1.0.0 format. Follow the [LibreChat setup](REMOTE_CLIENTS.md#librechat-agent-plugins) to make the server and its workflow skill available to authorized users.

## OpenClaw

Choose a Store or Partners bundle and follow the [OpenClaw setup](OPENCLAW.md) to enable the native OAuth connection with a limited first-read tool filter.

## Agent Skills CLI

Install a workflow into a coding agent from your project directory. The CLI prompts you to choose supported agents and an installation scope. Read the selected workflow before installing it.

```sh
npx skills add tanqory/mcp-connectors --skill tanqory-catalog-contract
npx skills add tanqory/mcp-connectors --skill tanqory-theme-review-readiness
```

Use `npx skills add tanqory/mcp-connectors --list` to see the available skills. Each skill requires the matching Tanqory MCP connection and your separate OAuth consent. Use the matching [client setup](README.md#client-setup) unless you have already configured the connector.

Read the public skill pages for [Store catalog contract](https://www.skills.sh/tanqory/mcp-connectors/tanqory-catalog-contract) and [Partners theme review readiness](https://www.skills.sh/tanqory/mcp-connectors/tanqory-theme-review-readiness).

See [Vercel's Agent Skills guide](https://vercel.com/kb/guide/agent-skills-creating-installing-and-sharing-reusable-agent-context) for supported agents and installation scope. Discovery on skills.sh is driven by genuine installs. The commands above use the public source repository directly.

## Check the connection

Store connects to `https://mcp.tanqory.com`. Partners connects to `https://mcp.tanqory.com/partners`. Each requires separate OAuth authorization. Check the account, selected shop or organizations, and requested permissions. Cancel if the access is broader than intended.

For a first read, ask for the connected shop name or ask which partner organizations you can access.

For help, email [Tanqory Support](mailto:support@tanqory.com) with the client name and connector. Leave out tokens, passwords and customer data.

[Compare desktop and mobile captures and annotate draft changes locally](clients/workflows/README.md#compare-previews-and-request-edits).
