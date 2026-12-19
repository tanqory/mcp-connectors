# Tanqory Powers for Kiro

Install a custom Power directly from its Tanqory GitHub repository or from a local copy of this repository. Each Power uses a hosted HTTP MCP server and OAuth. Choose the service you need. Check for an existing connection under the same name before installing.

| Power | Hosted endpoint | Requested scopes |
| --- | --- | --- |
| [Tanqory Store](https://github.com/tanqory/kiro-tanqory-store) | `https://mcp.tanqory.com` | `read_products`, `read_inventory`, `read_themes` |
| [Tanqory Partners](https://github.com/tanqory/kiro-tanqory-partners) | `https://mcp.tanqory.com/partners` | `partners` |

## Install

In Kiro IDE, open **Powers → Add Custom Power → Import power from GitHub**. Paste the dedicated repository URL for the desired Power from the table above, review the package and select **Install**. The public repositories expose each Power separately with its manifest at the repository root.

To use a local copy instead, select **Import power from a folder**. Choose the subfolder that contains the desired `plugin.json`, review the files and select **Install**.

With Kiro CLI, run the command for your service from the repository root.

**Store**

```sh
kiro-cli powers install ./powers/tanqory-store
```

**Partners**

```sh
kiro-cli powers install ./powers/tanqory-partners
```

## Check the connection

Sign in to Kiro before using MCP tools. Review the Tanqory consent screen. Stop if the requested scopes differ from the table, if the tenant is wrong, or if the client preapproves tool calls. Keep credentials and tokens out of files and chat.

- For Store, select a test store. Ask Kiro to call `get_shop` once and report only the store name. Allow that read only.
- For Partners, access follows the user's roles and may include multiple organizations and actions that change data. Use a test identity with access only to a sandbox. Ask Kiro to call `partner_organizations` once and report only the count. Allow that read only.

These examples leave the tool approval list empty. Check your client's effective settings before continuing. Kiro CLI 3.11.1 installed, registered and removed each version 1.0.0 package in an isolated profile. Version 1.0.1 adds the license and dedicated distribution repositories. OAuth, live tool discovery and the GitHub import flow still need a signed-in test.

## Remove

Run `kiro-cli powers uninstall tanqory-store` or `kiro-cli powers uninstall tanqory-partners`. In the IDE use **Powers → Installed → Uninstall**. To revoke an existing OAuth grant, remove that connection separately in Tanqory.

[Install Kiro Powers](https://kiro.dev/docs/powers/installation/) · [Kiro MCP settings](https://kiro.dev/docs/mcp/configuration/) · [Tanqory MCP tools](https://docs.tanqory.com/connectors/tools/) · [Privacy Policy](https://tanqory.com/legal/privacy) · [Tanqory support](mailto:support@tanqory.com)
