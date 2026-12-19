# Tanqory Store Power for Kiro

Inspect the products, inventory and themes of one Tanqory store through Kiro with merchant-approved OAuth access. The Power connects to the hosted Tanqory Store MCP server and includes workflow guidance.

## Install in Kiro

Open Kiro's Powers panel, select Add Custom Power → Import power from GitHub, and enter `https://github.com/tanqory/kiro-tanqory-store`. Select the Tanqory Store Power and confirm the installation.

When Kiro opens your Tanqory sign-in, select the intended store and review the requested `read_products`, `read_inventory` and `read_themes` scopes. Ask Kiro to call `get_shop` once and report only the store name. Approve the call if the target and permissions are correct.

Kiro CLI 3.11.1 installed and removed the earlier package with the same MCP configuration. Authenticated calls in Kiro and the GitHub import flow have yet to be verified. See [installing Powers](https://kiro.dev/docs/powers/installation/) for supported clients.

This repository distributes the Kiro-specific package maintained in [tanqory/mcp-connectors](https://github.com/tanqory/mcp-connectors/tree/main/powers/tanqory-store). The remote server is hosted by Tanqory.

[Tanqory MCP documentation](https://docs.tanqory.com/connectors/) · [Privacy Policy](https://tanqory.com/legal/privacy) · [Terms of Service](https://tanqory.com/legal/terms) · [Support](mailto:support@tanqory.com) · [License](LICENSE)
