# Tanqory in Goose

Goose CLI 1.63.0 completed one authenticated `get_shop` call against the synthetic Example store on 13 December 2026. The native client handled OAuth PKCE S256, MCP connection, tool discovery and execution. The result identified Example, THB and Asia/Bangkok. A deterministic model fixture ran only on loopback; no hosted model, paid model call or write operation was used. This qualifies the bounded transport/executor case, not every tool, live-model reasoning, Partners or public marketplace acceptance.

## Keep the requested scopes narrow

In Goose 1.63.0, setting `scopes` without `client_id` fails with `invalid config: scopes requires client_id`. Omitting scopes can select the authorization server's broader advertised scopes. For the narrow test, register a dedicated **public OAuth client** through Tanqory's advertised dynamic registration endpoint, then use Goose's supported pre-registered-client configuration. No client secret is needed.

Register metadata for your own installation: `token_endpoint_auth_method: none`, grant types `authorization_code` and `refresh_token`, response type `code`, and scope `read_products read_inventory read_themes`. Set a free loopback callback port with `GOOSE_OAUTH_CALLBACK_PORT`; the exact Goose callback path is `/oauth_callback`, for example `http://127.0.0.1:51832/oauth_callback`. The registered redirect must match your chosen port. Use your own returned public client ID, not another installation's ID.

A minimal Example-store configuration is:

```yaml
extensions:
  tanqory-store:
    name: Tanqory Store
    type: streamable_http
    uri: https://mcp.tanqory.com/stores/example
    client_id: ${TANQORY_GOOSE_STORE_CLIENT_ID}
    scopes:
      - read_products
      - read_inventory
      - read_themes
    available_tools:
      - get_shop
    enabled: true
    timeout: 60
```

Set `TANQORY_GOOSE_STORE_CLIENT_ID` to your registered public client ID. Start Goose with the same `GOOSE_OAUTH_CALLBACK_PORT`. Inspect consent: only Example and the three reads above. If the consent mentions opening a new store after a separate approval each time, that does not authorize creating one in this read-only test. Stop if a different store or broader scopes appear. The available-tools list bounds this example to `get_shop`; remove or expand it only for separately intended operations.

For a real store, change the URI to its actual `/stores/<storeHandle>` endpoint and authorize that store. Existing accounts can also use the canonical root endpoint to select a store. The completed test used only the Example endpoint.

## Partners is a separate connection

The Partners endpoint is `https://mcp.tanqory.com/partners` with scope `partners` and a suitable partner-organization role. Register a separate public client and provide its ID in `TANQORY_GOOSE_PARTNERS_CLIENT_ID`. The repository's two-connector template keeps both entries disabled until their client IDs and intended access are configured. Do not treat Store authorization as Partners authorization. Partners native execution has not been qualified in this Goose test.

Tokens stay in Goose's own local credential storage. Never put access/refresh tokens or a client secret into shared YAML, a repository, screenshots or submission packages. Access can be ended through the Tanqory account's Security > Devices controls.

Official references: [Goose extensions](https://goose-docs.ai/docs/getting-started/using-extensions/), [Goose 1.63.0](https://github.com/aaif-goose/goose/releases/tag/v1.63.0), [Tanqory connectors](https://docs.tanqory.com/connectors/).
