# Tanqory in Factory Droid

Merge [the starter configuration](clients/factory.mcp.json) into your project `.factory/mcp.json`. Complete OAuth with `droid mcp auth`, then inspect `droid mcp list`. Choose the intended store and review its requested access.

The Store entry requests product, inventory and theme reads. Partners uses the separate `partners` scope. For separate stores, replace the Store URL with `https://mcp.tanqory.com/stores/<handle>` and use a distinct entry name per store.

This configuration follows the current [official MCP schema](https://docs.factory.com/harness/mcp). Authenticated Tanqory runtime in Droid and inclusion in Factory's curated registry remain unqualified. Existing portable Claude Code plugins may also be imported by Droid, as described in its [plugin documentation](https://docs.factory.com/harness/plugins).
