# Tanqory in Replit

Connect Replit Agent to one Tanqory store, or to Tanqory Partners, through the hosted MCP service. No copied bearer token or local server is required. A Tanqory account and membership of the selected store, or a partner account for Partners, are required.

- [Add Tanqory Store to Replit](https://replit.com/integrations?mcp=eyJkaXNwbGF5TmFtZSI6IlRhbnFvcnkgU3RvcmUiLCJiYXNlVXJsIjoiaHR0cHM6Ly9tY3AudGFucW9yeS5jb20ifQ%3D%3D)
- [Add Tanqory Partners to Replit](https://replit.com/integrations?mcp=eyJkaXNwbGF5TmFtZSI6IlRhbnFvcnkgUGFydG5lcnMiLCJiYXNlVXJsIjoiaHR0cHM6Ly9tY3AudGFucW9yeS5jb20vcGFydG5lcnMifQ%3D%3D)

Inspect the display name and endpoint in the install dialog, then choose Test & save and complete Tanqory OAuth. For a particular store, use `https://mcp.tanqory.com/stores/<handle>` instead. Only authorize the store and permissions you intend to use. Replit custom MCP availability depends on your account and workspace permissions.

After connecting, verify `get_shop`, a small `search_products` query, and `theme_get` before making changes. Inspect and approve any state-changing operation. Some Tanqory generation tools can incur plan charges. Authenticated Tanqory tool calls in Replit have not yet been qualified; publishing these install links does not mean the server is accepted into Replit’s curated catalog.

Privacy: https://tanqory.com/legal/privacy

Support: https://support.tanqory.com

Official references: [Connect via MCP](https://docs.replit.com/build/connect-via-mcp) and [install-link payload](https://docs.replit.com/features/mcp/overview#share-your-own-install-link).
