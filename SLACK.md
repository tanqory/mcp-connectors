# Tanqory MCP in Slackbot

Tanqory is testing its Slack integration. The app is not yet available in the Slack Marketplace. The examples below are for workspaces with an administrator-installed app and access to Slackbot AI.

## What to ask Slackbot

Connect the Tanqory service you need in Slackbot, sign in to Tanqory and review the requested permissions. Each person connects their own account. Store and Partners use separate OAuth connections.

- **Store** — Ask “Find up to five products with Linen in the name and list their titles.” The `search_products` tool searches the selected store. It needs product read access. Replace Linen with a product name from your catalog. Confirm the selected store before you run the search.
- **Partners** — Ask “Which partner organizations can I access and what is my role in each?” The `partner_organizations` tool lists the organizations available to your partner account.

Both examples request a read. Check which tool Slackbot proposes before approving a call. Decline any unexpected action. Keep store and organization details out of shared conversations.

Slack lists [MCP connections](https://slack.com/help/articles/52414744085139-Connect-Slackbot-to-other-apps-with-MCP) across plans. [Slackbot usage limits](https://slack.com/help/articles/53579676130195-Slackbot-limits-and-credit-usage) depend on your plan and remaining trial or preview messages. For help, email [Tanqory support](mailto:support@tanqory.com) with the service name and error message. Omit tokens, passwords and customer data.

## Administrator setup and test status

[clients/slack.app-manifest.json](clients/slack.app-manifest.json) is a proposed Slack app manifest for the Slackbot MCP Client. It declares Tanqory Store and Partners with native Streamable HTTP and Dynamic Client Registration. It contains no client secret, merchant token or signing secret. It requests only Slack's `mcp:connect` bot scope. It does not request message-history or message-posting scopes.

A workspace administrator must create or select the appropriate Slack app, review this manifest, configure the original Tanqory app icon, and approve installation. If you already have an app, preserve its existing features and ask its owner to review the MCP additions before applying them. For a connection to one named store, change the Store endpoint to `https://mcp.tanqory.com/stores/<handle>`. Each Slack user then completes Tanqory OAuth for the store or partner account they may access. Review the actual requested scopes before consenting.

## Test results on 14 December 2026

Native app registration, manifest validation and installation passed in an isolated QA workspace. Approved Tanqory OAuth connections saved actual tool snapshots for 68 Store tools and nine Partners tools. The original icon and description were saved and their previews checked. The QA workspace still prompts for an upgrade when opening Slackbot AI. We have not confirmed a tool call from Slackbot. Public OAuth distribution setup, Marketplace eligibility and Marketplace review remain pending. The availability of Slackbot MCP in a workspace depends on that workspace's plan and administrator settings.

Follow [Slack's official Slackbot MCP Client guide](https://docs.slack.dev/ai/slackbot-mcp-client/) and its linked Marketplace distribution requirements. Tanqory's hosted endpoints enforce their own OAuth and scopes. The presence of Slack identity metadata alone never authorizes a Tanqory request.

Native Slack Create from manifest validation on 13 December 2026 rejected DCR entries that referenced an `auth_provider_key` without an existing external provider. The proposed DCR entries therefore omit that optional reference and let Slack discover OAuth from the MCP endpoint. The corrected manifest reached the native Review your app step with exactly one scope, `mcp:connect`. The app was subsequently created and installed in the isolated QA workspace with that scope, and both Tanqory OAuth tool snapshots were saved. These discovery results do not certify Slackbot execution or Marketplace acceptance.
