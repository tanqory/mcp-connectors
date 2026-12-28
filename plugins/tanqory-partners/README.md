# Tanqory Partners

Inspect development stores, theme versions and validation results for your Tanqory partner organization. The plugin supplies a separate remote MCP server connection and workflow guidance for eligible partner accounts. Tools and permitted actions follow the organization and the role assigned to the signed-in user.

Server: https://mcp.tanqory.com/partners

## Install in Claude

[Open Tanqory Partners in Claude](https://claude.ai/plugins/id/538566f8-ab0b-489c-93b2-11edeec4240f%40anthropic-plugin-directory?via=directory) and select **Add**. [Follow the setup guide](https://docs.tanqory.com/connectors/claude-partners/) to connect the intended partner organization. For tools alone, use the [Tanqory Partners MCP connector](https://claude.ai/directory/tanqory-partners) by TANQORY PTE. LTD. Choose one connection for the same account.

In Claude Code 2.1.275 or later, install from Tanqory’s own marketplace with this command instead.

```text
/plugin install tanqory-partners --marketplace tanqory/mcp-connectors
```

Check your organization name and role before selecting a development store or theme version.

[Support](https://tanqory.com/contact) · [Privacy](https://tanqory.com/legal/privacy) · [Terms](https://tanqory.com/legal/terms)

## Connect and use

Install the plugin, connect Tanqory Partners in your client and complete Tanqory OAuth. Review the requested `partners` scope. Ask the client to list your organizations and verify the intended organization and role before continuing.

Start with a read-only request. These example prompts exercise documented Partner tools when the corresponding organization data is available to your account:

- "List the partner organizations I can access and their roles using `partner_organizations`."
- "List themes for my selected partner organization using `partner_theme_list` and report their latest versions and review statuses."
- "List development stores for my selected organization using `partner_development_stores`. Report which stores can receive a draft theme version and the development store limit."

Use the [tool catalog](https://docs.tanqory.com/connectors/tools/) to review tool behavior. For development store creation, theme installation, theme submission and withdrawal, review each proposed action and confirm the exact organization, theme version and development store when applicable. Tanqory uses a separate confirmation step for partner write tools. Keep merchant Store access in its own Store connection.

## Theme review readiness skill

Use `tanqory-theme-review-readiness` ahead of theme review. Ask the plugin to identify the exact organization and candidate version, inspect its stored checks, and summarize blockers, review status and development-store readiness. The [workflow](skills/tanqory-theme-review-readiness/SKILL.md) performs read-only assessment, with [synthetic release examples](skills/tanqory-theme-review-readiness/references/release-example.md) showing failed, incomplete and passing check evidence for distinct versions.

## Data handling

The installed bundle contains connection configuration, workflow guidance, documentation and brand assets. Its remote server uses HTTPS at `https://mcp.tanqory.com/partners`, with OAuth authorization, dynamic client registration and token exchange at `https://api.tanqory.com`. The client opens Tanqory sign-in for authorization. The plugin ships without local MCP executables, dependency installers, hooks or embedded credentials.

The client transmits the user-directed tool arguments to Tanqory and receives tool responses, which may include partner organization and role information, theme metadata, validation results and development store information. Requests to install or submit a theme version result in a server-side build, check or submission as specified by the chosen tool after your confirmation. Request and display only the information needed for the task. Claude processes the conversation and the returned tool results under your applicable Anthropic customer agreement or the [Anthropic Privacy Policy](https://www.anthropic.com/legal/privacy).

The client handles the OAuth credentials and connection. Tanqory enforces the authorized scope and partner role. You can revoke Tanqory access in your account's Security settings under Devices, as described in the [connection guide](https://docs.tanqory.com/connectors/).

[Tanqory Privacy Policy](https://tanqory.com/legal/privacy) · [Terms of Service](https://tanqory.com/legal/terms)

## Support

If a request is denied, check the selected organization and your partner role. If a theme operation fails a validation check, read the saved check results before proposing a correction. Direct questions about access or failed operations to Tanqory support.

The [package version](plugin.json) tracks these connection files. Tanqory updates the hosted MCP server separately. Directory acceptance and authenticated runtime compatibility must be verified separately.

[Contact Tanqory support](mailto:support@tanqory.com)

[Support site](https://tanqory.com/contact) · [Security reports](mailto:security@tanqory.com) · [License](LICENSE)

## Workflows in 1.3.0

- [Compare versions and prepare recovery](skills/tanqory-partner-compare/SKILL.md)
- [Hand a staged storefront to the merchant](skills/tanqory-partner-handoff/SKILL.md)
- [Take a partner theme through review](skills/tanqory-partner-release/SKILL.md)
- [Prepare a theme sandbox](skills/tanqory-partner-sandbox/SKILL.md)
- [Assess theme review readiness](skills/tanqory-theme-review-readiness/SKILL.md)

The client discovers the skills included in this package. Tool availability depends on OAuth permissions. Clients that support MCP Apps can display interactive tool results when the server advertises a view. Other clients keep the standard text and image results.
