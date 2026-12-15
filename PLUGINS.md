# Install a Tanqory plugin

Choose **Store** for one shop or **Partners** for development stores and theme reviews. Use one setup method per connector in each client. Skip the plugin if you have already added the same MCP URL manually.

## VS Code

[Install Store](https://vscode.dev/redirect?url=vscode%3A%2F%2Fchat-plugin%2Finstall%3Fsource%3Dtanqory%252Fmcp-connectors%26plugin%3Dtanqory-store) · [Install Partners](https://vscode.dev/redirect?url=vscode%3A%2F%2Fchat-plugin%2Finstall%3Fsource%3Dtanqory%252Fmcp-connectors%26plugin%3Dtanqory-partners) · [Browse the Tanqory marketplace](https://vscode.dev/redirect?url=vscode%3A%2F%2Fchat-plugin%2Fadd-marketplace%3Fref%3Dtanqory%252Fmcp-connectors)

Open a link in desktop VS Code. Review the repository and plugin name before confirming. The browse link registers the marketplace without installing a plugin. These [plugin links](https://code.visualstudio.com/docs/agent-customization/agent-plugins) require `chat.plugins.enabled` and Copilot Agent Host support. If your organization permits direct MCP connections, you can also use the [editor setup](README.md#client-setup).

## Claude Code

In a Claude Code session on version 2.1.275 or later, run **one** of these commands.

**Store**

```text
/plugin install tanqory-store --marketplace tanqory/mcp-connectors
```

**Partners**

```text
/plugin install tanqory-partners --marketplace tanqory/mcp-connectors
```

To install from a terminal, add the marketplace once with `claude plugin marketplace add tanqory/mcp-connectors`. Then run `claude plugin install tanqory-store@tanqory` or `claude plugin install tanqory-partners@tanqory`. Run `claude plugin list` to check the installation. See [Claude Code plugin installation](https://code.claude.com/docs/en/plugins/install).

## GitHub Copilot CLI

Add the Tanqory marketplace once, then browse its two plugins.

```sh
copilot plugin marketplace add tanqory/mcp-connectors
copilot plugin marketplace browse tanqory
```

Choose `copilot plugin install tanqory-store@tanqory` or `copilot plugin install tanqory-partners@tanqory`. Use `copilot plugin list` to confirm installation and `copilot mcp list` to check the server. This uses the [repository marketplace](https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/plugins-finding-installing) independently of the GitHub MCP Registry.

## Codex CLI

Add the Tanqory marketplace once with `codex plugin marketplace add tanqory/mcp-connectors`. Then run `codex plugin add tanqory-store@tanqory` or `codex plugin add tanqory-partners@tanqory`. Run `codex plugin list` to confirm installation. The [Codex guide](CODEX.md) also offers a manual setup limited to one tool per connector.

## Cursor

Add [Store](https://cursor.com/install-mcp?name=tanqory-store&config=eyJ1cmwiOiJodHRwczovL21jcC50YW5xb3J5LmNvbSJ9) or [Partners](https://cursor.com/install-mcp?name=tanqory-partners&config=eyJ1cmwiOiJodHRwczovL21jcC50YW5xb3J5LmNvbS9wYXJ0bmVycyJ9) as a remote MCP server. Check the name and URL in Cursor. If registration fails, see the [current connection notes](DIRECTORIES.md#connect-directly).

## Check the connection

Store connects to `https://mcp.tanqory.com`. Partners connects to `https://mcp.tanqory.com/partners`. Each requires separate OAuth authorization. Check the account, selected shop or organizations, and requested permissions. Cancel if the access is broader than intended.

For a first read, ask for the connected shop name or ask which partner organizations you can access.

For help, email [Tanqory Support](mailto:support@tanqory.com) with the client name and connector. Leave out tokens, passwords and customer data.
