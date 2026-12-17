# DropSlop: AI content detector MCP server

[![DropSlop MCP server](https://glama.ai/mcp/servers/DropSlop/dropslop-mcp/badge)](https://glama.ai/mcp/servers/DropSlop/dropslop-mcp)

[![Indexed on TensorBlock MCP Index](https://mcp-index.tensorblock.co/v1/servers/github-dropslop-dropslop-mcp-6ed8369c/badge.svg)](https://www.tensorblock.co/mcp/servers/github-dropslop-dropslop-mcp-6ed8369c)

Check whether text reads as AI-written, see which phrases make it read that way, and audit a whole site, from Claude, ChatGPT, Cursor or any MCP client. **No account or API key is needed for a few calls a day.**

- Remote MCP endpoint (streamable HTTP): `https://dropslop.ai/mcp`
- Manifest: https://dropslop.ai/.well-known/mcp.json
- Official MCP Registry: `ai.dropslop/dropslop`
- Website and docs: https://dropslop.ai/developers/

> A mark is a signal, not a verdict on a person. Scores are estimates. Short passages say less on their own, and good human writing is sometimes marked. Never use a result to accuse, grade or discipline anyone.

## Connect

**Claude Code**
```bash
claude mcp add --transport http dropslop https://dropslop.ai/mcp
```

**Claude Desktop / claude.ai:** Settings > Connectors > Add custom connector, URL `https://dropslop.ai/mcp`.

**Cursor / VS Code / other clients** (`mcp.json`):
```json
{ "mcpServers": { "dropslop": { "type": "http", "url": "https://dropslop.ai/mcp" } } }
```

**Clients that only start local (stdio) servers:** run the bridge in `stdio/`. It is Python with no dependencies and forwards each message to `https://dropslop.ai/mcp`.
```json
{ "mcpServers": { "dropslop": { "command": "python3", "args": ["/path/to/dropslop-mcp/stdio/dropslop_mcp.py"] } } }
```
Or with Docker: `docker build -t dropslop-mcp .` then `docker run -i --rm dropslop-mcp`. Set `DROPSLOP_API_KEY` to use a free account's key.

Then ask: *"Check this paragraph: does it read as AI-written, and which phrases?"*

## Tools

| Tool | What it does |
|---|---|
| `dropslop_detect` | Score one or more texts for how strongly they read as AI-written: `p_ai` (0.0 to 1.0) and a band (CLEAN, WARM, HOT). |
| `dropslop_xray` | Go paragraph by paragraph and sentence by sentence, and mark the specific phrases that read as AI-written, with reasons. |
| `dropslop_site_audit` | Crawl a domain, sitemap or URL list and score each page, so you can see which pages read most machine-made. |
| `dropslop_critique_for_agent` | Fast draft critique for an editing agent: which paragraphs to edit, and which names and numbers must not change. |
| `dropslop_diff_gate` | Pre-publish PASS/WARN/BLOCK check on a git diff's added prose. |
| `dropslop_humanize`, `dropslop_surgical_humanize`, `dropslop_reroll_paragraph` | Rewrite a draft sentence by sentence to read more natural. Review names, numbers and quotes before publishing. |
| more | Voice profile and voice match, citation check, information-gain check, authorship and edit-history tools: see `tools/list`. |

Over the free daily allowance, a call returns a plain message with a link to a free account.

## Without MCP: plain HTTP

```bash
curl -G "https://dropslop.ai/v1/check" --data-urlencode "text=Paste a short passage here."
```
OpenAPI: https://dropslop.ai/openapi.json

## Agent Skill

`SKILL.md` (and `skills/dropslop-check/`) is an Anthropic Agent Skill that tells Claude when and how to check text with DropSlop. Download the zip from https://dropslop.ai/skills/dropslop-check.zip and add it in Claude under Settings > Capabilities > Skills.

## Also available

Chrome and Firefox extensions, a Google Docs add-on and a WordPress plugin: https://dropslop.ai/apps/
