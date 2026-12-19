# Tanqory in LM Studio, LibreChat and Open WebUI

Use the Store server for one shop and the Partners server for partner organizations. These clients support native remote MCP and OAuth with dynamic client registration (DCR). Tanqory-specific authenticated tool calls in these three clients have yet to be qualified.

| Server | MCP server URL | Starter OAuth scope | First read |
| --- | --- | --- | --- |
| `tanqory-store` | `https://mcp.tanqory.com` | `read_products` | `get_shop` |
| `tanqory-partners` | `https://mcp.tanqory.com/partners` | `partners` | `partner_organizations` |

Review each connection separately. Choose the intended store or partner account and approve only the necessary access. If a client requests more access than you intend to grant, cancel the authorization.

## LM Studio

Use an LM Studio release with [MCP OAuth support](https://lmstudio.ai/docs/integrations/mcp-remote). In the Program tab, open Install → Edit mcp.json and add the entry you need from the [shared HTTP configuration](clients/cursor.mcp.json) under `mcpServers`. Use an OAuth-capable release even if an earlier LM Studio release accepts MCP configuration.

You can also open the relevant [LM Studio install URI](https://lmstudio.ai/docs/app/mcp/deeplink) with your system's LM Studio protocol handler. Copy one URI into a browser address bar or use the manual configuration above.

Store

```text
lmstudio://add_mcp?name=tanqory-store&config=eyJ1cmwiOiJodHRwczovL21jcC50YW5xb3J5LmNvbSJ9
```

Partners

```text
lmstudio://add_mcp?name=tanqory-partners&config=eyJ1cmwiOiJodHRwczovL21jcC50YW5xb3J5LmNvbS9wYXJ0bmVycyJ9
```

Review the server details in the app, enable the connection and complete the browser sign-in. These entries leave OAuth discovery and scopes to the client and authorization server. Check the requested permissions before approval, then use the matching read in the table to verify the connection.

## LibreChat

For a deployment-managed MCP connection, merge the desired entry from [clients/librechat.yaml](clients/librechat.yaml) into your existing `librechat.yaml` under `mcpServers`. Restart LibreChat after updating the configuration. The supplied configuration uses the starter scopes in the table and DCR.

Alternatively, if your role can create servers, open MCP Settings, select Add MCP, and enter the chosen name and URL. Choose Streamable HTTPS transport and OAuth authentication, then enter the matching starter scope. Leave the client ID, client secret and discovery endpoint fields empty. Save and connect your account from MCP Settings. If sign-in opens when you enable the server in a conversation, complete it there.

LibreChat supports DCR during the first connection. The deployment's public address must match the configured `DOMAIN_SERVER` so the OAuth callback returns to the correct LibreChat instance. See [LibreChat MCP](https://www.librechat.ai/docs/features/mcp) and [MCP configuration](https://www.librechat.ai/docs/configuration/librechat_yaml/object_structure/mcp_servers#oauth-callback-url).

### LibreChat Agent Plugins

For deployments that support the [experimental Agent Plugins 1.0.0 format](https://www.librechat.ai/docs/configuration/agent_plugins), an operator can install Tanqory's existing packages. Download or clone the [public repository](https://github.com/tanqory/mcp-connectors) and copy the entire directory for the package you want into the LibreChat deployment's plugin directory (the default is `./plugin`, configured with `DEPLOYMENT_PLUGINS_DIR`). Keep the original directory names.

- [Store package](plugins/tanqory-store) — Store MCP server and catalog contract audit skill.
- [Partners package](plugins/tanqory-partners) — Partners MCP server and theme review readiness skill.

Restart LibreChat and check its plugin startup diagnostics. The skill should appear in the Skills list and the matching connector in the Tool Library according to the deployment's access policy. Plugin MCP configuration uses the server's OAuth defaults, so review the sign-in consent. Use one MCP definition per server. No command hooks are required.

LibreChat Marketplace v2 is scoped to each deployment. Where enabled and permitted, a tenant owner can publish their own configured remote MCP server after connecting it, subject to that deployment's moderation rules. See [LibreChat Marketplace](https://www.librechat.ai/docs/features/marketplace).

## Open WebUI

An administrator can add each connection in Settings → Integrations → Tools → Connectors. Set the WebUI URL in Settings → General to the correct user-facing deployment address first. Choose a stable `WEBUI_SECRET_KEY` for stored OAuth credentials.

1. Select Add (+) → MCP, and choose the MCP (Streamable HTTP) connection type.
2. Set the URL and use the matching server name from the table as the Connection ID.
3. Select OAuth 2.1 (dynamic client registration) for authentication. Under Advanced, enter the matching OAuth scope from the table and keep the OAuth resource parameter on Automatic. Optionally set the Function Name Filter List to the first-read tool for a limited initial tool set.
4. Select Register Client and Save. Grant access only to the intended Open WebUI users or groups.
5. For each user, enable the server from the + tools menu in a chat. Finish browser sign-in in the same Open WebUI account and at its configured address, then perform the corresponding first read.

See [Open WebUI's MCP guide](https://docs.openwebui.com/features/tools/mcp/) for registration, per-user sign-in and tool filtering. This setup uses Open WebUI's native connection form and works independently of whether Tanqory is listed in its central connector catalog.
