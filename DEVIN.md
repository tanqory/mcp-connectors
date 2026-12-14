# Tanqory in Devin CLI

Choose **Store** to work with a merchant store. Choose **Partners** to inspect your partner organizations and their development stores or themes. Each connection requires separate authorization.

## Connect one endpoint

1. Open [the Tanqory starter configuration](clients/devin.mcp_config.json). Copy just the entry you need into the `mcpServers` object of `.devin/mcp_config.local.json` in a trusted project. Preserve existing entries. Keep local configuration out of version control.
2. For a named store, set `url` to `https://mcp.tanqory.com/stores/<handle>`, replacing `<handle>` with the first part of the store's `.mytanqory.com` address. Alternatively, leave the Store URL unchanged to choose a store during sign-in. Keep `https://mcp.tanqory.com/partners` for Partners.
3. Run `devin mcp list` in that project and verify the intended endpoint. Listing a configured URL alone does not confirm a connection.
4. Run `devin mcp login tanqory-store` or `devin mcp login tanqory-partners` for the selected entry. Confirm your account, store or organization, and every permission on the consent screen.

**Read-only Store setup.** The template requests `read_products`, `read_inventory` and `read_themes`. Devin CLI 3000.17.16 requested additional scopes, including writes, during a Store sign-in test. If you want only those three reads, cancel when the prompt asks for anything more. Do not edit the authorization URL. [Qwen Code](QWEN.md) and [OpenCode](OPENCODE.md) offer separate configuration examples.

## Check the connection without running a model

Open the command palette in a connected Devin session. Look for MCP prompt names prefixed with `mcp__tanqory-store__` or your configured server name. You can inspect the names without running the prompts. Never run a store-building prompt just to test discovery.

In an isolated Store session on 14 December 2026, Devin advertised four prompt names over ACP using an existing three-read authorization for a synthetic example store. That prior authorization had required scope correction. The test did not invoke any prompt, call business tools, or test Partners. A Devin account or a supported plan may be required for other features.

[Devin MCP configuration](https://docs.devin.ai/cli/extensibility/mcp/configuration) · [Devin MCP prompt discovery](https://docs.devin.ai/cli/extensibility/mcp/overview) · [Tanqory setup](https://docs.tanqory.com/connectors/)
