# Tanqory Partners Power for Kiro

Inspect Tanqory partner organizations, development stores and theme review readiness from Kiro. The Power connects to the separate hosted Tanqory Partners MCP server and follows the signed-in member's organization roles.

## Install in Kiro

Open Kiro's Powers panel, select Add Custom Power → Import power from GitHub, and enter `https://github.com/tanqory/kiro-tanqory-partners`. Select the Tanqory Partners Power and confirm the installation.

When Kiro opens your Tanqory sign-in, review the requested `partners` scope. Ask Kiro to call `partner_organizations` once and report only the organization count. Approve the call if the target and permissions are correct. Review and approve any subsequent action separately.

Kiro CLI 3.11.1 installed and removed the earlier package with the same MCP configuration. Authenticated calls in Kiro and the GitHub import flow have yet to be verified. See [installing Powers](https://kiro.dev/docs/powers/installation/) for supported clients.

This repository distributes the Kiro-specific package maintained in [tanqory/mcp-connectors](https://github.com/tanqory/mcp-connectors/tree/main/powers/tanqory-partners). The remote server is hosted by Tanqory.

[Tanqory MCP documentation](https://docs.tanqory.com/connectors/tools/) · [Privacy Policy](https://tanqory.com/legal/privacy) · [Terms of Service](https://tanqory.com/legal/terms) · [Support](mailto:support@tanqory.com) · [License](LICENSE)
