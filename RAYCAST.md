# Tanqory in Raycast

Raycast supports remote OAuth MCP connections with its AI MCP feature on eligible plans. You can connect Tanqory directly using Raycast’s built-in MCP commands while the [Raycast registry contribution](https://github.com/raycast/extensions/pull/35522) is under review.

1. Open Raycast and search for **Install MCP Server**, or choose **Install New Server** in **Manage MCP Servers**.
2. Give the connection a name and choose HTTP for transport. For Store enter `https://mcp.tanqory.com`; for one named store use `https://mcp.tanqory.com/stores/<handle>`. For Partners enter `https://mcp.tanqory.com/partners` as a separate connection.
3. Choose Dynamic OAuth, then install and select Sign In. Check the Tanqory account and the requested permissions. For Store select the intended shop; the Partners scope applies to the organizations your role allows.
4. Once the server is running in Manage MCP Servers, start with a bounded read: the store name for Store, or the list of accessible organizations for Partners.

Raycast also supports importing a JSON file containing `mcpServers`. Download the [shared remote MCP configuration](clients/claude-code.mcp.json), inspect the two URLs, and use Raycast’s **Import MCP Servers** command if you want to add both. Start only the connector you need and sign in separately. See the [Raycast MCP manual](https://manual.raycast.com/ai/model-context-protocol) for import, authentication and removal.

Raycast 2.16.2 previously completed native OAuth and bounded reads for both Tanqory servers. Those checks covered store identity and partner organization discovery, not every tool or the curated Raycast Store listing.
