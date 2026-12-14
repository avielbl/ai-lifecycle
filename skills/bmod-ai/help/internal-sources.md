---
title: Internal knowledge sources for AI Lifecycle research
when: Connecting or using Jira, Confluence, SharePoint, network shares, paper mirrors, or internal MCP servers for research
tags: [sources, jira, confluence, mcp, air-gapped, imports, research]
related: [ai/lifecycle]
---

# Internal knowledge sources

AI Lifecycle reads internal knowledge through BMad's central `[core.knowledge_sources.<id>]` entries, so every BMad skill sees the same sources. Alex's `sources` capability detects and records them; the `bmad-customize` skill writes them to `_bmad/custom/config.toml` (team) or `_bmad/custom/config.user.toml` (personal).

## How a source is recorded

| Source | `kind` | `tool` | `target` | `scope` |
| --- | --- | --- | --- | --- |
| Jira over MCP | `mcp` | exact MCP server name | `project=ABC,DEF` | `["research"]` |
| Confluence over MCP | `mcp` | exact MCP server name | `space=ENG` | `["research"]` |
| SharePoint over MCP (org-provided server only) | `mcp` | exact MCP server name | library or site | `["research"]` |
| Paper search or arXiv mirror over MCP | `mcp` | exact MCP server name | collection, if any | `["literature"]` |
| Export drop folder | `path` | — | `{project-root}/imports/<jira\|confluence\|sharepoint\|docs>` | `["research"]` |
| Mounted network share | `path` | — | the mount path | `["research"]` |
| Background folder of PDFs | `path` | — | any path the user names | `["research", "literature"]` |

- **Ids** are lowercase kebab-case and say what the source is, such as `jira-fraud`, `confluence-eng`, or `imports-jira`.
- **`guidance`** says what the source holds and how to read it, such as "Post-mortems are labelled `postmortem`" or "CSV exports from Issue Navigator".
- **The MCP server name is exact.** It is the name registered in the IDE or MCP config, never a guess or a normalized form. Air-gapped networks often run their own internal MCP servers (mirrors and gateways), so an air-gapped project can still have `kind = "mcp"` sources.
- **Exports are the fallback.** A source with no reachable MCP server is a `path` entry pointing at its folder under `imports/`, which the project gitignores because exports often hold sensitive data.

Example, as `bmad-customize` writes it:

```toml
[core.knowledge_sources.jira-fraud]
kind = "mcp"
tool = "atlassian"
target = "project=FRAUD"
scope = ["research"]
guidance = "Post-mortems and model-incident tickets; prioritize resolved issues."

[core.knowledge_sources.imports-confluence]
kind = "path"
target = "{project-root}/imports/confluence"
scope = ["research"]
guidance = "Unzipped space exports and page PDFs."
```

## How agents read them

`uv run "{project-root}/_bmad/scripts/resolve_config.py" --project-root "{project-root}" --resolve-sources --scope research` (or `--scope literature`) returns the active sources for that scope plus untagged general ones. For a `path` source the result carries `resolved_target`. `mode = "disabled"` in a higher layer mutes an inherited source.
