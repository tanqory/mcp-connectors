# Qwen Code

Tanqory provides two remote MCP endpoints:

- Store: `https://mcp.tanqory.com`
- Partners: `https://mcp.tanqory.com/partners`

## Configure starter read access

Merge [the Qwen configuration](clients/qwen.settings.json) into your project's `.qwen/settings.json`, or into the settings file opened by Qwen Code. Preserve unrelated settings. This configuration requests starter Store read scopes and the Partners scope, with `trust: false`.

Open `/mcp`, select the server and choose Authenticate. Review the actual Tanqory authorization screen, select your store or partner organization and approve only the access you intend to use. Authenticate the two endpoints separately.

## Install the extension

After reviewing this repository, run:

```sh
qwen extensions install https://github.com/tanqory/mcp-connectors
```

The repository also contains a Claude-compatible marketplace. If the installer offers a plugin picker, review its selection and installation summary. The root extension contains both Tanqory endpoints; installation does not grant either endpoint access to your account. Qwen can convert the root Gemini manifest into its native extension format.

The root extension has no explicit starter scope restriction. Its actual Store authorization request can therefore include read and write permissions, test checkout, store settings and store visibility. Review consent before connecting. Use the starter configuration above when you want its narrower requested read scopes, and avoid configuring duplicate entries for the same endpoint.

Use Ask permissions mode while testing. A successful first read is a useful connection check; it does not establish that every tool is qualified.

## Observed qualification

Official Qwen Code 0.29.10 installed the public repository at commit `ba656b1b09cddfa8be04af89b608a44a7f4d4114` in an isolated configuration. Its native extension list reported Tanqory enabled with both MCP endpoint names. The native MCP manager reached the Tanqory OAuth consent page for the Example test store using DCR and S256.

At this checkpoint, the Qwen client grant and authenticated discovery/tool calls remain pending. No Qwen model reasoning, all-tool compatibility or curated marketplace approval is claimed. The CLI displayed the portable plugin version 1.0.0; the root Gemini and converted Qwen manifests were version 1.0.1.

References: [Qwen extensions](https://github.com/QwenLM/qwen-code-docs/blob/main/website/content/en/users/extension/introduction.md), [Qwen MCP setup](https://github.com/QwenLM/qwen-code/blob/main/docs/users/features/mcp.md).
