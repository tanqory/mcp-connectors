# Qwen Code

Tanqory provides two remote MCP endpoints:

- Store: `https://mcp.tanqory.com`
- Partners: `https://mcp.tanqory.com/partners`

## Install a project extension

Use one setup method per server. If you already configured the same server in settings, skip that extension. Qwen Code gives a matching settings entry precedence.

Download or clone [this repository](https://github.com/tanqory/mcp-connectors). From its root, save the source path with `SOURCE="$PWD"`. In the same terminal, change to the project where you want to use Qwen Code. Inspect the [Store manifest](extensions/qwen/tanqory-store/qwen-extension.json) or [Partners manifest](extensions/qwen/tanqory-partners/qwen-extension.json) before running the corresponding command.

Alternatively, download the [Store extension ZIP](https://github.com/tanqory/mcp-connectors/releases/download/plugins-v1.1.2/tanqory-store-qwen-extension-1.0.0.zip) or [Partners extension ZIP](https://github.com/tanqory/mcp-connectors/releases/download/plugins-v1.1.2/tanqory-partners-qwen-extension-1.0.0.zip) and extract it to a dedicated folder. From the destination project, run `qwen extensions install "/path/to/extracted-folder" --scope project --local-only`, using the actual extracted path.

**Store** requests product, inventory and theme reads.

```sh
qwen extensions install "$SOURCE/extensions/qwen/tanqory-store" --scope project --local-only
```

**Partners** requests the `partners` scope. This can cover multiple organizations and allow changes according to your roles.

```sh
qwen extensions install "$SOURCE/extensions/qwen/tanqory-partners" --scope project --local-only
```

Run `qwen extensions list` in the target project to check workspace activation. Start Qwen Code and choose Authenticate in `/mcp`. Verify the URL, account and requested permissions. Cancel if the access exceeds what you intend. These extensions set `trust` to `false` and do not filter tools. Review every proposed change. See [Qwen's MCP guide](https://qwenlm.github.io/qwen-code-docs/en/users/features/mcp/) for encrypted credential storage before signing in.

To remove an extension, run `qwen extensions uninstall tanqory-store` or `qwen extensions uninstall tanqory-partners`. This may affect other projects using that extension. Revoke any OAuth grant separately.

Qwen Code 0.29.10 loaded both extensions in an isolated workspace. The test checked server URLs, requested scopes, activation, isolation and removal. It made no OAuth or model calls. The connection tests below used manual configuration.

## Configure starter read access

Merge [the Qwen configuration](clients/qwen.settings.json) into your project's `.qwen/settings.json`, or into the settings file opened by Qwen Code. Preserve unrelated settings. This configuration requests starter Store read scopes and the Partners scope, with `trust: false`. It pins the public Tanqory OAuth authorization, token and registration endpoints: in Qwen Code0.29.10, automatic discovery replaced configured starter scopes with the broader advertised scope list. The explicit endpoints preserved the configured three Store read scopes in the observed native consent. Keep the public URLs synchronized with Tanqory discovery; they are not secrets.

Open `/mcp`, select the server and choose Authenticate. Review the actual Tanqory authorization screen, select your store or partner organization and approve only the access you intend to use. Authenticate the two endpoints separately.

## Install the extension

After reviewing this repository, run:

```sh
qwen extensions install https://github.com/tanqory/mcp-connectors
```

The repository also contains a Claude-compatible marketplace. If the installer offers a plugin picker, review its selection and installation summary. The root extension contains both Tanqory endpoints; installation does not grant either endpoint access to your account. Qwen can convert the root Gemini manifest into its native extension format.

The root extension has no explicit starter scope restriction. Its actual Store authorization request can therefore include read and write permissions, test checkout, store settings and store visibility. Review consent before connecting. Use the starter configuration above when you want its narrower requested read scopes, and avoid configuring duplicate entries for the same endpoint.

The consent may also disclose the ability to open a new store, with approval required for each creation. Read the complete consent even when the listed Store scopes are reads.

Use Ask permissions mode while testing. A successful first read is a useful connection check; it does not establish that every tool is qualified.

## Observed qualification

Official Qwen Code 0.29.10 installed the public repository at commit `ba656b1b09cddfa8be04af89b608a44a7f4d4114` in an isolated configuration. Its native extension list reported Tanqory enabled with both MCP endpoint names. The native MCP manager reached the Tanqory OAuth consent page for the Example test store using DCR and S256.

On 13 December 2026, the owner approved Qwen Code MCP Client for the synthetic Example store with `read_products`, `read_inventory` and `read_themes`. The official 0.29.10 client completed OAuth/DCR/S256, discovered the allowlisted `get_shop` tool plus four prompts and ten resources, and executed one approved `get_shop` read through its native `tool_search`/`tool_call` dispatcher. The hosted server returned Example, THB and Asia/Bangkok. No write or new-store operation was invoked.

A local test fixture selected the read. The official Qwen MCP executor connected to the hosted Tanqory server. This check covered the Store connection and a single tool call. The CLI and fixture exited after the test. The portable plugin display version 1.0.0 and root/converted manifest version 1.0.1 are separate version formats.

The Store test used the same explicit OAuth fields as the starter configuration and the named resource `https://mcp.tanqory.com/stores/example`, with `includeTools: ["get_shop"]`. Use the actual handle of your store and authorize it separately.

## Partners connection check

On 14 December 2026, the MCP client bundled with Qwen Code 0.29.10 connected to `https://mcp.tanqory.com/partners` using the `partners` scope. It discovered nine tools. One read of `partner_organizations` returned the expected organizations. The test made no changes and sent no requests to a model.

The `partners` scope follows your organization roles and can allow changes. Check the organizations listed on the consent screen before accepting. Limiting which tools your client can call does not reduce the OAuth permissions granted to the client.

[Qwen extensions](https://github.com/QwenLM/qwen-code-docs/blob/main/website/content/en/users/extension/introduction.md), [Qwen MCP setup](https://github.com/QwenLM/qwen-code/blob/main/docs/users/features/mcp.md).
