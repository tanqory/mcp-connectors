# Tanqory MCP in Slackbot

Tanqory is testing its Slack integration. The app is not yet available in the Slack Marketplace. The examples below are for workspaces with an administrator-installed app and access to Slackbot AI.

## What to ask Slackbot

Connect the Tanqory service you need in Slackbot, sign in to Tanqory and review the requested permissions. Each person connects their own account. Store and Partners use separate OAuth connections.

- **Store** — Ask “Find up to five products with Linen in the name and list their titles.” The `search_products` tool searches the selected store. It needs product read access. Replace Linen with a product name from your catalog. Confirm the selected store before you run the search.
- **Partners** — Ask “Which partner organizations can I access and what is my role in each?” The `partner_organizations` tool lists the organizations available to your partner account.

Both examples request a read. Check which tool Slackbot proposes before approving a call. Decline any unexpected action. Keep store and organization details out of shared conversations.

Slack lists [MCP connections](https://slack.com/help/articles/52414744085139-Connect-Slackbot-to-other-apps-with-MCP) across plans. [Slackbot usage limits](https://slack.com/help/articles/53579676130195-Slackbot-limits-and-credit-usage) depend on your plan and remaining trial or preview messages. For help, email [Tanqory support](mailto:support@tanqory.com) with the service name and error message. Omit tokens, passwords and customer data.

## Administrator setup and test status

[Preview the Tanqory app in Slack](https://api.slack.com/apps?new_app=1&manifest_json=%7B%22display_information%22%3A%7B%22name%22%3A%22Tanqory%22%2C%22description%22%3A%22Connect%20Slackbot%20to%20merchant-approved%20Tanqory%20Store%20and%20Partners%20tools.%22%7D%2C%22features%22%3A%7B%22bot_user%22%3A%7B%22display_name%22%3A%22Tanqory%22%7D%7D%2C%22oauth_config%22%3A%7B%22scopes%22%3A%7B%22bot%22%3A%5B%22mcp%3Aconnect%22%5D%7D%7D%2C%22mcp_servers%22%3A%7B%22tanqory_store%22%3A%7B%22url%22%3A%22https%3A%2F%2Fmcp.tanqory.com%22%2C%22auth_type%22%3A%22dynamic_client_registration%22%2C%22description%22%3A%22Work%20with%20one%20store%27s%20products%2C%20inventory%2C%20content%20and%20themes.%22%7D%2C%22tanqory_partners%22%3A%7B%22url%22%3A%22https%3A%2F%2Fmcp.tanqory.com%2Fpartners%22%2C%22auth_type%22%3A%22dynamic_client_registration%22%2C%22description%22%3A%22Work%20with%20partner%20development%20stores%2C%20theme%20versions%20and%20checks.%22%7D%7D%7D)

Use this link only for a new workspace app. It opens Slack's setup flow with both servers configured. Choose a test workspace and check the app name, both URLs and the single bot permission before creating anything. If Slack opens the app dashboard instead, choose **Create New App → From a manifest** and paste the JSON linked below. Skip app creation if your workspace already has Tanqory. This setup creates a workspace-owned app that connects to Tanqory's hosted services.

[clients/slack.app-manifest.json](clients/slack.app-manifest.json) is a proposed Slack app manifest for the Slackbot MCP Client. It declares Tanqory Store and Partners with native Streamable HTTP and Dynamic Client Registration. It contains no client secret, merchant token or signing secret. It requests only Slack's `mcp:connect` bot scope. It does not request message-history or message-posting scopes.

A workspace administrator must create or select the appropriate Slack app, review this manifest, configure the original Tanqory app icon, and approve installation. If you already have an app, preserve its existing features and ask its owner to review the MCP additions before applying them. For a connection to one named store, change the Store endpoint to `https://mcp.tanqory.com/stores/<handle>`. Each Slack user then completes Tanqory OAuth for the store or partner account they may access. Review the actual requested scopes before consenting.

## Test results on 14 December 2026

Native app registration, manifest validation and installation passed in an isolated QA workspace. Approved Tanqory OAuth connections saved actual tool snapshots for 68 Store tools and nine Partners tools. The original icon and description were saved and their previews checked. The QA workspace still prompts for an upgrade when opening Slackbot AI. We have not confirmed a tool call from Slackbot. Public OAuth distribution setup, Marketplace eligibility and Marketplace review remain pending. The availability of Slackbot MCP in a workspace depends on that workspace's plan and administrator settings.

Follow [Slack's official Slackbot MCP Client guide](https://docs.slack.dev/ai/slackbot-mcp-client/) and its linked Marketplace distribution requirements. Tanqory's hosted endpoints enforce their own OAuth and scopes. The presence of Slack identity metadata alone never authorizes a Tanqory request.

Native Slack Create from manifest validation on 13 December 2026 rejected DCR entries that referenced an `auth_provider_key` without an existing external provider. The proposed DCR entries therefore omit that optional reference and let Slack discover OAuth from the MCP endpoint. The corrected manifest reached the native Review your app step with exactly one scope, `mcp:connect`. The app was subsequently created and installed in the isolated QA workspace with that scope, and both Tanqory OAuth tool snapshots were saved. These discovery results do not certify Slackbot execution or Marketplace acceptance.
