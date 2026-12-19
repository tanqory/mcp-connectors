# Tanqory in Docker MCP Toolkit

Use Docker MCP Toolkit with the `docker mcp profile` commands (Docker Desktop 4.62 or later, or a compatible Docker MCP Gateway release). You can add the Tanqory hosted services directly to your own profile while the [curated Docker catalog submission](https://github.com/docker/mcp-registry/pull/8708) is under review.

## Add Store or Partners to a profile

Download or clone this repository. From its root, create the profile for your use case and add the corresponding local server definition. Use a new profile name of your choice if the example name already exists.

**Store**

```sh
docker mcp profile create --name tanqory-store
docker mcp profile server add tanqory-store --server file://./clients/docker/tanqory-store.yaml
```

**Partners**

```sh
docker mcp profile create --name tanqory-partners
docker mcp profile server add tanqory-partners --server file://./clients/docker/tanqory-partners.yaml
```

In Docker Desktop MCP Toolkit, open the matching profile and authorize the corresponding Tanqory remote server with OAuth. Review the requested access. Choose the intended store for Store; the Partners scope applies to the organizations your account role allows. No token or OAuth client secret is included in these files.

Use `docker mcp profile show tanqory-store` or `docker mcp profile show tanqory-partners` to confirm the selected server. Connect your AI client following the [Docker Toolkit CLI instructions](https://docs.docker.com/ai/mcp-catalog-and-toolkit/cli/), or run `docker mcp gateway run --profile tanqory-store` / `docker mcp gateway run --profile tanqory-partners` through a compatible client. For Store, ask for the name of the connected shop. For Partners, ask which partner organizations you can access.

The public [Docker server-entry specification](https://github.com/docker/mcp-gateway/blob/main/docs/server-entry-spec.md) defines the local remote/OAuth configuration declared in these files. Docker MCP Gateway 0.44.3 previously completed fresh OAuth and bounded live reads for both Tanqory servers in isolated Linux profiles. The two downloadable local definitions follow that remote configuration format; their separate import through a current Docker Desktop version has not been tested. Access and tools depend on the grant and your Tanqory role.
