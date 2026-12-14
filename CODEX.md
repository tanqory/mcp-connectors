# Tanqory in Codex CLI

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

Codex CLI 0.172.0 loaded both entries locally and reported the expected HTTP endpoints and tool filters. The CLI advertises the `--scopes` option for login. Sign-in and tool execution were not tested in this check.

[Codex MCP configuration](https://developers.openai.com/codex/mcp/) · [Public connector documentation](https://docs.tanqory.com/connectors/)
