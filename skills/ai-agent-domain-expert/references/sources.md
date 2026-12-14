# Capability: Internal Sources

## Overview
Records where the organization's knowledge lives (Jira, Confluence, SharePoint, network shares, paper mirrors, export folders) as BMad `core.knowledge_sources` entries. `domain-research`, `advise` and Maya's `literature-review` then read them without asking again, and so does every other BMad skill. Run it once per project, and again when sources change. For the mapping and examples, load `--topic ai/internal-sources`.

You never write `_bmad/custom/` yourself: the `bmad-customize` skill writes and validates the entries.

## Operating Instructions
1. **Show what is configured:** `uv run "{project-root}/_bmad/scripts/resolve_config.py" --project-root "{project-root}" --resolve-sources --include-disabled`. List each source as `id`: kind, tool, target, scope, mode. When the user only wanted to see them, stop here.
2. **Detect MCP servers (best effort):** read `{project-root}/.mcp.json`, the harness's MCP config when you can read it (for example `~/.claude.json`, `.cursor/mcp.json`, `.vscode/mcp.json`), and the tools visible in this session (`mcp__<server>__*`). Match server names and tools against `atlassian`, `jira`, `confluence`, `sharepoint`, `ms-365`, `filesystem`, `arxiv`, `paper`, `scholar`. Confirm: "Detected: atlassian (Jira and Confluence), filesystem. Use these for research?"
3. **Ask about servers you cannot see, always:** "Are there other or internal MCP servers, such as mirrors or gateways on an air-gapped network?" An air-gapped network does not mean no MCP. For each server the user names, record the **exact name registered in the IDE or MCP config** and which source it serves. Never guess or normalize a name.
4. **Collect each source** in one message, with a recommendation for each:
   - `target`: Jira project keys (`project=FRAUD,RISK`), Confluence space keys (`space=ML`), SharePoint library, share mount path, or paper collection.
   - `scope`: `research` (domain research and advise), `literature` (literature review), or both.
   - `guidance`: one line on what the source holds and how to read it, such as "Post-mortems carry the `postmortem` label".
   - No server for a source: it becomes a `path` entry at `{project-root}/imports/<jira|confluence|sharepoint|docs>`. Prefer `path` for a **mounted** share, even when a filesystem MCP server exists, since native file tools read it better. SharePoint is a `path` export unless the organization provides a server.
   - **Team or personal:** sources the whole team uses are team entries (committed `_bmad/custom/config.toml`); a personal mount or a private server is a personal entry (`_bmad/custom/config.user.toml`).
5. **Review gate:** show the exact TOML blocks, one `[core.knowledge_sources.<id>]` table per source with `kind`, `tool` (MCP only), `target`, `scope` and `guidance`, and the file each goes to. Ids are lowercase kebab-case naming the source, such as `jira-fraud` or `imports-confluence`. Wait for approval.
6. **Write through `bmad-customize`:** invoke it with the approved blocks and their files; it edits the file and validates with `resolve_config.py --check`. When it is not installed, say so and offer to install it the way `{skill-root}/bmod.toml` says this skill was installed. To mute an inherited source rather than delete it, set `mode = "disabled"` in the higher layer.
7. **Export folders:** for each `path` source under `imports/`, create the folder, check that the project `.gitignore` ignores `imports/*` except `!imports/README.md` (add both lines when missing, since exports often hold sensitive data), and print the export how-to:
   - Jira: Issue Navigator → Export → CSV (all fields) or XML, into `imports/jira/`.
   - Confluence: Space settings → Export space (HTML or XML, unzipped) or page PDFs, into `imports/confluence/`.
   - SharePoint: downloaded documents into `imports/sharepoint/`.
   - Papers and loose documents: PDFs into `imports/docs/`, or any folder the user names.
   - Optional: `imports/MANIFEST.md` describing what each export holds.
8. **Confirm:** run step 1's command again and show the result. Credentials stay in environment variables or the MCP server's own config, never in `_bmad/`.

**Headless:** accept the detected servers, make every undetected source a `path` entry under `imports/`, ask nothing, and return the proposed blocks without writing them.
