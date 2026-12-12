# Tanqory MCP in Slackbot

[clients/slack.app-manifest.json](clients/slack.app-manifest.json) is a proposed Slack app manifest for the Slackbot MCP Client. It declares Tanqory Store and Partners with native Streamable HTTP and Dynamic Client Registration. It contains no client secret, merchant token or signing secret. It requests only Slack's `mcp:connect` bot scope; it does not request message-history or message-posting scopes.

A workspace administrator must create or select the appropriate Slack app, review this manifest, configure the original Tanqory app icon, and approve installation. Do not replace an existing production app manifest wholesale: preserve its existing features and have the owner review added MCP connectivity. For a connection to one named store, change the Store endpoint to `https://mcp.tanqory.com/stores/<handle>`. Each Slack user then completes Tanqory OAuth for the store or partner account they may access. Review the actual requested scopes before consenting.

Native app registration, Slack manifest validation, workspace installation, Tanqory OAuth, tool execution and Slack Marketplace review have not been completed for this manifest. This file is not a public listing or certification. The availability of Slackbot MCP in a workspace depends on that workspace's plan and administrator settings.

Follow [Slack's official Slackbot MCP Client guide](https://docs.slack.dev/ai/slackbot-mcp-client/) and its linked Marketplace distribution requirements. Tanqory's hosted endpoints enforce their own OAuth and scopes; the presence of Slack identity metadata alone never authorizes a Tanqory request.

Native Slack Create from manifest validation on 13 December 2026 rejected DCR entries that referenced an `auth_provider_key` without an existing external provider. The proposed DCR entries therefore omit that optional reference and let Slack discover OAuth from the MCP endpoint. The corrected manifest reached the native Review your app step with exactly one scope, `mcp:connect`. Creation/installation, OAuth, runtime checks and Marketplace review remain pending; manifest validation alone does not certify execution.
