# Tanqory in Codex CLI

Choose one setup method per connector. The marketplace installs a plugin with its bundled MCP server. The manual starter below limits Codex to one tool per connector. Avoid configuring the same connector both ways.

## Install from the Tanqory marketplace

Add the public GitHub repository once and inspect the available plugins.

```sh
codex plugin marketplace add tanqory/mcp-connectors
codex plugin list --marketplace tanqory --available --json
```

For one store, install **Tanqory Store**.

```sh
codex plugin add tanqory-store@tanqory
```

For development stores and theme reviews, install **Tanqory Partners**.

```sh
codex plugin add tanqory-partners@tanqory
```

Check the installed plugins and server URLs.

```sh
codex plugin list --marketplace tanqory
codex mcp list
```

Store connects to `https://mcp.tanqory.com`. Partners connects to `https://mcp.tanqory.com/partners`. The plugins use separate OAuth connections. Review the account and requested access before approving either connection. The plugins do not apply the manual starter’s tool filters.

To uninstall one plugin, use `codex plugin remove tanqory-store@tanqory` or `codex plugin remove tanqory-partners@tanqory`.

Codex CLI 0.172.0 installed both version 1.0.2 plugins in a clean local profile and listed their expected URLs. A separate check used the unmodified Store plugin with a test shop, three read scopes and a single successful `get_shop` call. The client listed more tools than the test called. The check did not exercise writes or a live Partners connection. See [OpenAI’s plugin packaging guide](https://developers.openai.com/plugins/build/plugins) for repository marketplace details.

## Configure individual tools manually

Use either connector or both. In this configuration, **Store** reads shop details and **Partners** lists the partner organizations available to the signed-in account. The starter configuration exposes one tool per connector.

1. Open your Codex configuration at `~/.codex/config.toml`, or `$CODEX_HOME/config.toml` if you use a custom home. Copy the desired blocks from [clients/codex.config.toml](clients/codex.config.toml). Keep your other settings and avoid duplicate server names.
2. Check the entries you added with `codex mcp list`. Use `codex mcp get tanqory-store` or `codex mcp get tanqory-partners` to verify the URL and enabled tool.
3. Run only the sign-in command for the connector you want. Review the account, store or organization and requested access before allowing it. Cancel if the request includes unexpected permissions.

**Store**

```sh
codex mcp login tanqory-store --scopes read_products,read_inventory,read_themes
```

**Partners**

```sh
codex mcp login tanqory-partners --scopes partners
```

The `enabled_tools` list filters tools in Codex. OAuth scopes and your Tanqory role determine account access. The `partners` scope can cover multiple organizations according to your role. Keep credentials out of the configuration file.

Codex CLI 0.172.0 loaded both entries locally and reported the expected HTTP endpoints and tool filters. The CLI advertises the `--scopes` option for login. A separate test with a shop-specific Store URL and the three read scopes above completed sign-in and returned the expected test shop from `get_shop`.

[Codex MCP configuration](https://developers.openai.com/codex/mcp/) · [Public connector documentation](https://docs.tanqory.com/connectors/)
