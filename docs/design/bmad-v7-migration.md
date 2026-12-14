# BMad v7 migration plan: ai-lifecycle 6.0.0

**Status:** approved 2026-12-14 — all recommendations (D1–D11) accepted; implemented in 6.0.0
**Target:** ai-lifecycle 6.0.0, a v7 `bmod` community module that requires BMad Core Tools ≥ 7.0.0

## Sources reviewed

| Source | State read |
| --- | --- |
| [bmad-code-org/bmad-builder](https://github.com/bmad-code-org/bmad-builder) | `644c568`: repo retired; README points to Toolsmith |
| [bmad-code-org/BMAD-METHOD](https://github.com/bmad-code-org/BMAD-METHOD) | `466d382` (v7.2.1): `docs/toolsmith/*`, `docs/reference/module-files.md`, `docs/reference/configuration.md`, `docs/customize/add-modules.md`, `docs/start/install-bmad.md`, `CHANGELOG.md` v7.0.0, Toolsmith `modes/migrate.md`, `shapes/{agent,multi-skill-module}`, `scripts/scan_legacy_module.py`, core `setup.py`, `validate_manifests.py`, `action.yml` |
| [bmad-code-org/bmad-installer](https://github.com/bmad-code-org/bmad-installer) | `fd2f8dc` (v7.2.1): README, `modules.yaml` |
| [bmad-code-org/bmad-plugins](https://github.com/bmad-code-org/bmad-plugins) | README, `catalog.toml` |
| Skills CLI (`vercel-labs/skills`) | Docs for source formats, `update`, and pinning (via Context7) |

Not verified by execution: I read Toolsmith's scanner but did not run it, and I have not built a prototype or run `npx skills add` or `validate_manifests.py`. Phase 1 verifies these by running them.

## 1. What changed in BMad v7 (as it affects us)

v7 (2026-11-29) rebuilds BMad on the open Agent Skills format. **BMad Builder is retired and replaced by Toolsmith** (Smithy, `bmad-toolsmith`, plus `bmad-eval`), which lives in BMAD-METHOD under `skills/toolsmith/`. The changes that touch this module:

| Area | v6 (what we target today) | v7 |
| --- | --- | --- |
| Install | `npx bmad-method install --custom-source <git-url>`, which discovers skills via `.claude-plugin/marketplace.json` | `npx skills add <owner>/<repo>/skills --skill '*'` (any Git URL, local path, or `#tag`), or `npx bmad-method install -m method,<source>`, a wrapper over the Skills CLI |
| Module metadata | `module.yaml`, `module-help.csv`, per-skill `bmad-manifest.json` | One `bmod-<code>/` record folder: `bmod.toml`, `roster.toml`, `help/routing.toml`, optional `retired.toml` and `migration-<n>.toml`. Each member skill carries a small `bmod.toml` |
| Setup | Module ships a `<code>-setup` skill with merge scripts | `bmad setup <code>` reads the record in place. **Setup skills are obsolete.** |
| Config | `_bmad/config.yaml` + `config.user.yaml` (YAML), module keys at top level | Layered TOML: `_bmad/config.toml` → `_bmad/custom/config.toml` → `_bmad/custom/config.user.toml`. Module keys are `modules.<code>.<key>`, read with `resolve_config.py` at activation |
| Setup questions | select, multi-select, result templates, conditional, directories, headless | Only `key`, `prompt`, `default`, `scope` (scalar strings). Silent defaults go in `[bmod.config_defaults]`. No directories, no validation, no headless mode |
| Removed core keys | `user_name`, `communication_language`, `document_output_language`, … | Gone; `bmad setup` deletes them |
| Help | `bmad-help` + `module-help.csv` | `bmad` (renamed) + `help/routing.toml` + `[skill.help]` per skill + `help/<topic>.md`. The routing digest has a **5,500-byte budget** for a multi-skill module |
| Agents | Persona prose in `SKILL.md` | Agent shape: `SKILL.md` activation steps + `customize.toml` (`[agent]` persona and `[[agent.menu]]`) + `references/<capability>.md`. Teams override through `_bmad/custom/<skill>.toml`. `roster.toml` exposes agents to `bmad` and `bmad-party-mode` |
| Integrations | (module-defined) | `[core.knowledge_sources.<id>]` (`kind = mcp\|cli\|path\|url`, `target`, `scope`, `guidance`) as the central read-in config. Rollout status: the schema exists but `bmad setup` does not ask for it yet; set it with `bmad-customize` |
| Updates | `npx bmad-method install --action quick-update` | `bmad setup` / `bmad status` compare installed `[bmod].version` with the one at `update_source` (`main` branch). Renames and removals go through `retired.toml`; file moves go through `migration-<n>.toml` run by `bmad migrate <code>` |
| Shared scripts | Anywhere in the repo | Only skill folders are installed. Module-wide scripts are declared in `[bmod] scripts` and land in `_bmad/<code>/scripts/` |
| CI validation | (none upstream) | `uses: bmad-code-org/BMAD-METHOD@<sha>` runs `validate_manifests.py` over `skills/*/bmod.toml` |

## 2. How community modules work in v7

There is no community registry to submit to. The old `bmad-plugins-marketplace` repo is no longer reachable. `bmad-plugins` and the `bmad` agent's catalog (`modules.toml`) list only official and partner modules. A community module is **a Git repository in `bmod` layout**:

```bash
npx skills add avielbl/ai-lifecycle --skill '*'                 # latest main
npx skills add avielbl/ai-lifecycle#v6.0.0 --skill '*'          # pinned
npx bmad-method install -m method,avielbl/ai-lifecycle/skills   # with the official installer
# then, in the coding tool:  /bmad setup ai
```

Discoverability comes from [skills.sh](https://skills.sh/), which lists public GitHub repositories once people install them, and from our README. `--skill '*'` matters: it installs the `bmod-ai` record next to the skills. Without the record, `bmad setup ai` cannot see the module.

## 3. Gap analysis: ai-lifecycle 5.1.1 against v7

| Current artifact | v7 disposition |
| --- | --- |
| Skills at repo root (`ai-agent-*/`, `ai-setup/`) | Move under `skills/`, giving `update_source = "github:avielbl/ai-lifecycle/skills"` |
| `module.yaml` (root) + `ai-setup/assets/module.yaml` | Become `skills/bmod-ai/bmod.toml` (§5). Delete both |
| `ai-lifecycle.csv` + `ai-setup/assets/module-help.csv` | Become `help/routing.toml` + `[skill.help]` + `help/lifecycle.md`. Delete both |
| 5 × `bmad-manifest.json` (menu codes, phase, after/before, prompt file) | Become `[[agent.menu]]` in `customize.toml` + `[skill.help]` + stage routes. Delete |
| `ai-setup` → `configure` + merge/cleanup scripts | Replaced by `bmad setup ai`. Delete the scripts |
| `ai-setup` → `new-project` | **Must survive.** Move it to a new skill `ai-new-project` (§7) |
| `module.yaml` `agents:` (Alex, Sam, Maya, Kai, Jordan) | `roster.toml`, plus a party-mode group |
| `module_greeting`, `post_install_notes` | `post_install_message` |
| `directories:` + memory-bank seeding | No setup equivalent. Skills create folders and seed `memory/` on first write |
| Root `scripts/` (`init_project.py`, `llm_client.py`, template) | Not installable from the root. Move into `ai-new-project/scripts` and `assets/` |
| `ai-agent-mlops-engineer/scripts/{eda_analyzer,baseline_classifier,class_weights_calculator,clustering_explorer}.py` | Byte-identical copies of data-engineer's and not used by any mlops capability. Delete |
| `<skill>/scripts/tests/` | Move to root `tests/<skill>/` so installs don't copy them |
| Script calls like `python3 scripts/eda_analyzer.py` (cwd-relative) | `uv run "{skill-root}/scripts/eda_analyzer.py"` with PEP 723 inline dependencies (validator rule PATH-07 requires quoted paths) |
| `.claude-plugin/marketplace.json` + `update_marketplace.yml` | Delete. v7 installs from the repo directly |
| `package.json` (npm `files`; the Artifactory route never worked) | Delete |
| `validate_skills.yml` | Replace with the upstream action + pytest |
| No `LICENSE` (`marketplace.json` says MIT, `package.json` says ISC) | Add `LICENSE` |

### Why not run Smithy's migrate mode as-is

Toolsmith's migrate mode drives everything from `scan_legacy_module.py`. From reading its source, on this repo it would:

1. **Read the wrong `module.yaml`.** It takes the shallowest one (the thin root file), so it finds no `module_version` (we use `version`), no greeting, and agents as bare strings.
2. **Miss all 9 config keys.** It expects each key as a top-level mapping with `prompt`. Ours are in a `variables:` list.
3. **Delete `ai-setup/` whole**, because the name ends in `-setup`. That would lose the `new-project` capability.

Recommendation: migrate by hand, following `migrate.md`'s mapping rules and Toolsmith's shape templates. Then use **Smithy's validate and review modes** and `validate_manifests.py` as the quality gate.

## 4. Target layout

```text
ai-lifecycle/
├── skills/
│   ├── bmod-ai/                      # module record (inert)
│   │   ├── SKILL.md                  # stub: "run bmad setup ai"
│   │   ├── bmod.toml
│   │   ├── roster.toml
│   │   ├── retired.toml              # ai-setup → ai-new-project
│   │   ├── migration-1.toml          # v5 (BMad v6) project → v6 (BMad v7)
│   │   └── help/
│   │       ├── routing.toml          # ≤ 5,500-byte digest
│   │       ├── lifecycle.md          # stage 0–9 map, handoffs, review gates
│   │       └── memory-bank.md        # protocol shared by all agents
│   ├── ai-agent-domain-expert/       # SKILL.md, customize.toml, bmod.toml, references/{…}.md, references/guided/
│   ├── ai-agent-data-engineer/       # + scripts/
│   ├── ai-agent-researcher/          # + scripts/
│   ├── ai-agent-mlops-engineer/      # + scripts/get_next_task.py
│   ├── ai-agent-experimentation-engineer/
│   └── ai-new-project/               # SKILL.md, bmod.toml, scripts/init_project.py,
│                                     # assets/{llm_client.py, llm_config.yaml.template}
├── tests/<skill>/test_*.py
├── docs/ (tutorial.md, air-gapped.md, design/)
├── .github/workflows/validate.yml
├── README.md
└── LICENSE
```

## 5. Module record and config mapping

`skills/bmod-ai/bmod.toml` (sketch):

```toml
[bmod]
code = "ai"
version = "6.0.0"
update_source = "github:avielbl/ai-lifecycle/skills"
skills = ["ai-agent-domain-expert", "ai-agent-data-engineer", "ai-agent-researcher",
          "ai-agent-mlops-engineer", "ai-agent-experimentation-engineer", "ai-new-project"]
required_skills = [{ skill = "bmad", version = "7.0.0", source = "github:bmad-code-org/BMAD-METHOD/skills/core-tools" }]
recommended_skills = [
  { skill = "bmad-customize", source = "github:bmad-code-org/BMAD-METHOD/skills/core-tools" },
  { skill = "bmad-party-mode", source = "github:bmad-code-org/BMAD-METHOD/skills/core-tools" },
]
changelog_url = "https://github.com/avielbl/ai-lifecycle/releases"
pre_install_message = "6.0.0 requires BMad v7. Projects set up with BMad v6: run `bmad migrate ai` after setup to carry your old answers over."
post_install_message = """AI Lifecycle is ready. New project: ask for `ai-new-project`. Existing project: start Stage 1 with Alex (`ai-agent-domain-expert`). Ask `bmad` anytime for the next lifecycle step."""

[[bmod.config_questions]]
key = "output_folder"
prompt = "Where should lifecycle documents and the memory bank live?"
default = "{project-root}/docs"

[[bmod.config_questions]]
key = "prompt_flavor"
prompt = "Prompt flavor: `standard` (frontier models) or `guided` (mid-tier, small, or local models)?"
default = "standard"
scope = "user"

[bmod.config_defaults]
experiment_tracker = "none"
tracker_url = ""
tracker_offline = "auto"
```

| v6 key (`_bmad/config.yaml`, `ai:`) | v7 | Mechanism | Rationale |
| --- | --- | --- | --- |
| `ai_output_folder` | `modules.ai.output_folder` | Team question | Every project confirms it. Prose keeps `{ai_output_folder}`, bound at activation (Founder's `{record_folder}` pattern), which avoids 87 edits and a clash with core's `{output_folder}` |
| `ai_prompt_flavor` | `modules.ai.prompt_flavor` | User-scope question | Per-user, as approved in prompt-flavors.md. Select becomes free text |
| `ai_experiment_tracker`, `ai_tracker_url`, `ai_tracker_offline` | `modules.ai.*` | `config_defaults` | Stage 3 (architecture) decides the tracker. When it changes, the agent hands off to `bmad-customize` to write the team override. Conditional questions don't exist in v7 |
| `ai_llm_provider`, `ai_llm_model` | (none) | `ai-new-project` asks them | They only fill `configs/llm_config.yaml`, which is what `llm_client.py` reads |
| `ai_internal_sources` + `ai_mcp_servers` | `core.knowledge_sources.<id>` | `bmad-customize` writes them (§8) | Maps and multi-selects can't be bmod questions, and v7 has a native home for them |
| `user_name`, `communication_language`, `document_output_language` | (none) | Remove | Gone in v7 |

Key names drop the repeated `ai_` prefix (Toolsmith's migrate rule). Keeping `ai_*` is also valid; the cost is `modules.ai.ai_output_folder`.

## 6. Agents on the v7 runtime

Convert each `ai-agent-*` skill to Toolsmith's **agent shape**:

- **`SKILL.md`**: frontmatter description in canon form ("Maya the AI Researcher … Use when the user asks to talk to Maya or says architecture, detailed design, experiment analysis, literature review…"). Then the Conventions block (`{project-root}` = nearest `_bmad/`, `{skill-root}`) and the standard 8-step activation:
  1. `resolve_customization.py`, then persona and persistent facts.
  2. `resolve_config.py --key modules.ai.output_folder --key modules.ai.prompt_flavor [--key modules.ai.experiment_tracker …]`.
  3. Greet, then dispatch to `{agent.menu}`.
  4. The standing rules stay as "How Maya works": review gate, ask-don't-guess, no premature installs, harness degradation.
- **`customize.toml`**: `[agent]` (`name`, `title`, `icon`, `role`, `identity`, `communication_style`, `principles`, `persistent_facts = []`) plus one `[[agent.menu]]` per capability, each with `prompt = "Read {skill-root}/references/<capability>.md fully and follow it."`. Teams then get `_bmad/custom/ai-agent-researcher.toml` overrides for free.
- **`references/`**: the capability files move here unchanged except for paths. Guided overlays move to `references/guided/<capability>.md`. The flavor rule (load the overlay when `prompt_flavor = guided`; the overlay wins on conflict) stays in `SKILL.md`.
- **Memory bank**: keep the approved shared project bank (`{ai_output_folder}/memory/`). Do **not** adopt v7 memory-agent sanctums, which are private per-agent memory with a First Breath ritual and solve a different problem. Move the protocol paragraph, now repeated in 5 `SKILL.md` files, to `bmod-ai/help/memory-bank.md` and add a one-line pointer in each agent. Creating the bank on first write (header-only `index.md`, empty `imports.yaml`) moves from `ai-setup` step 4 into that protocol.
- **Output folders**: each capability `mkdir -p`s its stage folder on first write, replacing `directories:`.

`[skill.help]` per member (proposed):

| Skill | `phase` | `when` (≤ 1 line) | `after` |
| --- | --- | --- | --- |
| `ai-new-project` | anytime | Scaffold a new ML project (uv, git, tracker, compute, IDE glue) | `ai-agent-domain-expert` |
| `ai-agent-domain-expert` | analyze | Domain research, ideation/PRD, revision audit, past findings | `ai-agent-data-engineer` |
| `ai-agent-data-engineer` | analyze | EDA, data cleaning, baseline, notebooks | `ai-agent-researcher` |
| `ai-agent-researcher` | plan | Literature review, architecture, detailed design, result analysis | `ai-agent-mlops-engineer` |
| `ai-agent-mlops-engineer` | implement | TECHSPEC, infra, inference pipeline, deployment, decisions | `ai-agent-experimentation-engineer` |
| `ai-agent-experimentation-engineer` | implement | Training runs, results, HPO | `ai-agent-researcher` |

`help/routing.toml`: `[module]` role, `not_for` (general software delivery belongs to `method`), and 3–4 rules (review gate, stage order, the memory bank is append-only). `[[routes]]` covers entry routes (new project, existing project, "where am I?") and state routes (e.g. "TECHSPEC approved, no RUN log → experimentation-engineer"). Each points to `topic = "ai/lifecycle"` for the full stage table. Measure the digest against the 5,500-byte budget in CI.

`roster.toml`: the five agents with icons (proposed: Alex 🧭, Sam 🗄️, Maya 🔬, Kai ⚙️, Jordan 🧪), a one-line `intro` each, a two-sentence `persona`, and one group, `model-review` ("A results review where the team weighs a run against the research thesis"), `memory = false`.

## 7. `ai-setup` split

- `configure` is deleted. `bmad setup ai` does the job.
- `new-project` becomes the skill **`ai-new-project`**. `retired.toml`: `renamed = [{ from = "ai-setup", to = "ai-new-project" }]`, so `bmad setup` removes the old folder.
- `init_project.py` moves to `ai-new-project/scripts/`; `llm_client.py` and the template move to `ai-new-project/assets/`, which is what `copy_scripts` already copies into the user's project. The script also stops copying skills into `.claude/skills/`: the Skills CLI installs into each tool's folder (`.claude/skills`, `.agents/skills`, `.cline/skills`, `.agent/skills`). Today's copy step also drops every capability file, since `copy_claude_skills` copies only `SKILL.md` and `bmad-manifest.json`. The IDE glue (CLAUDE.md, AGENTS.md, Copilot prompt files) stays, with paths updated.
- New order of operations: `mkdir proj && cd proj` → `npx bmad-method install -m method,avielbl/ai-lifecycle/skills` (or `npx skills add`) → `/bmad setup ai` → `ai-new-project` scaffolds in place and asks for LLM provider/model, tracker, data location, compute, and git remote.

## 8. Internal sources: `core.knowledge_sources`

Map the approved integrations design onto v7's central read-in config:

| Our source and mode | `[core.knowledge_sources.<id>]` |
| --- | --- |
| Jira/Confluence over MCP | `kind = "mcp"`, `tool = "<exact server name>"`, `target = "project=ABC"` / `"space=ENG"`, `scope = ["research"]` |
| Export drop folder | `kind = "path"`, `target = "{project-root}/imports/jira"` |
| Network share | `kind = "path"`, `target = "<mount path>"` |
| Background PDF folder (air-gapped amendment) | `kind = "path"`, `target = "<user path>"`, `scope = ["background"]` |

A new **`sources`** menu item on Alex (domain expert) runs today's Step 2b: auto-detect MCP servers, always ask about internal servers (an air-gapped network does not mean no MCP), and record exact server names. It then hands the entries to `bmad-customize`, which writes them to `_bmad/custom/config.toml`. Per the agent shape, agents never write `_bmad/custom/` themselves. `domain-research` and `advise` read `resolve_config.py --resolve-sources --scope research`, and `literature-review` reads `--scope literature`, when they run, replacing `ai_internal_sources`/`ai_mcp_servers`. The rest of the approved design carries over unchanged: MCP-first, export fallback, `imports/` gitignored, per-run scope confirmation.

Benefit: any other BMad skill (Mary, `bmad-deep-recon`) sees the same sources. Risk: the schema is in "rollout", so pin `bmad` ≥ the version we test against.

## 9. Upgrade paths

**Projects already using ai-lifecycle 5.x on BMad v6.** v7's `bmad setup` ignores `_bmad/config.yaml`. Ship `bmod-ai/migration-1.toml` (`from = "5"`, `to = "6"`) that `bmad migrate ai` runs:
- `detect`: `_bmad/config.yaml` has an `ai:` section, or `ai_*` keys.
- `guide`: back up; write `output_folder` and the tracker keys under `[modules.ai]` in `_bmad/config.toml` and `prompt_flavor` to `_bmad/custom/config.user.toml`; turn `ai_internal_sources`/`ai_mcp_servers` into `core.knowledge_sources` entries via `bmad-customize`; leave `docs/` untouched (the layout doesn't change).
- `checklist`: backup exists; every old key is accounted for.

**Users still on BMad v6.** Cut a `v5` maintenance branch from tag `v5.1.1` (fixes only). The README tells v6 users to install `--custom-source https://github.com/avielbl/ai-lifecycle@v5.1.1`.

## 10. Air-gapped distribution

The internal network needs **BMad v7 before ai-lifecycle 6.0.0**, because `bmad` from core-tools is a hard requirement. Prerequisites to confirm internally:

1. Node 22+ and the `skills` and `bmad-method` npm packages, available from the internal npm registry. (Alternative: skip npx and use `npx skills add ./local-clone` from a mirrored checkout.)
2. A mirror of `BMAD-METHOD` on the internal Git server, as a git bundle like ours.
3. `uv` with a PyPI mirror (`UV_INDEX_URL`). BMad's core scripts declare `pyyaml` inline, so `uv run` resolves it at runtime.
4. Install: `npx skills add <internal-git-url>/ai-lifecycle.git --skill '*'`. The Skills CLI accepts generic HTTPS/SSH Git URLs, and `skills-lock.json` records that URL, so `npx skills update` keeps pulling from the internal server.
5. Update checks: `update_source` points at GitHub, so `bmad status` reports `could-not-check`. That is harmless, since setup still notices the local version bump after `npx skills update`. Optionally, an internal fork could rewrite `update_source` to an internal `https://` raw URL, but every member's `source` must match, so this is not worth it for v6.0.

Until the internal network has BMad v7, it stays on the `v5` line. The incremental-bundle flow in `docs/air-gapped.md` keeps working, but `quick-update` becomes `npx skills update` + `/bmad setup`.

## 11. CI and release

- `.github/workflows/validate.yml`: `uses: bmad-code-org/BMAD-METHOD@<pinned sha>` (bmod validation, including the digest budget), plus `uv run --with pytest -m pytest tests/`.
- Release = bump `[bmod].version` in the record only (no more four-file version sync), tag `vX.Y.Z`, create a GitHub release (it feeds `changelog_url`).
- Before 6.0.0, check against the steps in Toolsmith's `distribute-your-module.md`: install into a scratch project from the local path → `bmad setup ai` → `bmad status` → ask `bmad` "what's next for my ML project" and confirm the routing works.

## 12. Work breakdown

Branches merge to `main` per the usual review gate. **Release only after Phase 4**: after Phase 1 alone, agents read keys that nothing resolves.

| Phase | Branch | Scope | Done when |
| --- | --- | --- | --- |
| 0 | `chore/v5-line` | `v5` branch from `v5.1.1`; README note for BMad v6 users | Branch pushed (on request) |
| 1 | `feat/bmod-packaging` | `skills/` move; `bmod-ai` record, member `bmod.toml`s, roster, routing, `retired.toml`; split `ai-setup` → `ai-new-project`; delete legacy files and duplicate scripts; `tests/` move; LICENSE; CI | `validate_manifests.py` passes; pytest passes; `npx skills add ./ --skill '*'` in a scratch project lists 7 folders |
| 2 | `feat/v7-agents` | Agent shape for 5 agents (activation, `customize.toml`, `references/`, canon descriptions); config reads; `{skill-root}` script paths + PEP 723; memory-bank help topic and first-write seeding | Smithy **validate** + **review** clean; manual smoke test: `bmad setup ai` asks 2 questions; each agent activates and resolves config |
| 3 | `feat/knowledge-sources` | `sources` capability; `core.knowledge_sources` reads in research, literature-review and advise; update integrations design doc | Smoke test with one MCP source and one path source |
| 4 | `docs/v6-release` | `migration-1.toml`; README install/upgrade; tutorial; `air-gapped.md` rewrite; version 6.0.0 | `bmad migrate ai` converts a real v5 project; validation green; tag on request |

Optional after release: a `bmad-eval` baseline for one capability per agent (Toolsmith recommends it before publishing), and folding the planned flavor evaluation into `bmad-eval` variants.

## 13. Decisions for approval

| # | Decision | Recommendation |
| --- | --- | --- |
| D1 | Module code and skill names | Keep `ai` and all `ai-agent-*` names; only `ai-setup` is retired |
| D2 | Migration method | Hand-migrate per `migrate.md` rules, then gate with Smithy validate/review (the scanner mismatches our layout, §3) |
| D3 | Setup questions | Two questions (`output_folder` team, `prompt_flavor` user); tracker keys as silent defaults; LLM keys move to `ai-new-project` |
| D4 | Internal sources home | `core.knowledge_sources`, written through `bmad-customize` |
| D5 | Agent shape in 6.0.0 | Yes: full conversion (`customize.toml`, `references/`) in the same breaking release |
| D6 | Plugin/npm packaging | Delete `marketplace.json`, its workflow, and `package.json` |
| D7 | Scaffold skill name | `ai-new-project` |
| D8 | v5 → v6 project upgrade | Ship `migration-1.toml` |
| D9 | BMad v6 users | `v5` maintenance branch, fixes only |
| D10 | License | MIT (matches `marketplace.json`; `package.json`'s ISC is a leftover) |
| D11 | Memory | Keep the shared project memory bank; no per-agent sanctums |

## 14. Risks and open questions

- **Air-gapped timing.** 6.0.0 is unusable internally until BMad v7, its npm packages, and a PyPI mirror exist there (§10). Check what the internal network runs before tagging.
- **`core.knowledge_sources` is in rollout.** The schema could still change. Mitigate with a minimum `bmad` version and a smoke test per BMad minor release.
- **Routing digest budget.** Our 10-stage lifecycle has to fit in 5,500 bytes; the stage details live in `help/lifecycle.md`.
- **Skills CLI security scan** will likely rate some of our skills Med/High (scripts, MCP reads, external text), as it does BMad's own. Explain this in the README, as BMad does.
- **Harness glue.** Re-check the opencode and Copilot paths once the Skills CLI installs into `.agents/skills`. The Copilot prompt files point at skill paths.
- **Tracker changes after setup.** Defaults live in the record; a Stage 3 choice is persisted as a team override via `bmad-customize`. Confirm `resolve_config.py` returns the override before `infra` runs.

## 15. Implementation notes (6.0.0)

What the build verified, and where it departed from the plan above.

- **Verified by execution** in a scratch project with the Skills CLI and a local BMAD-METHOD v7.2.1 checkout: `npx skills add <repo> --skill '*'` installs all seven folders with their `references/` and scripts; `setup.py --status` sees module `ai` 6.0.0 with no problems and no unmet requirements; setup writes `[modules.ai]` (two answers, three silent defaults) and the personal `prompt_flavor`; `resolve_config.py`, `resolve_customization.py` (including a team override replacing a menu item by `code`), `knowledge.py` (digest section 2,321 bytes of the 5,500 budget, all three topics, search), `roster.py`, `--resolve-sources --scope research|literature` and `--check` all behave as designed; `knowledge.py` lists `migration-1.toml`; every helper runs from its skill folder with `uv run` and its PEP 723 header; `ai-new-project` scaffolds in place.
- **Not run locally:** `validate_manifests.py` as a standalone command. CI runs it through BMad's pinned GitHub Action. `tests/test_bmod_layout.py` checks the same invariants as our own tests, and the runtime checks it ends with (setup discovery, knowledge index, digest budget) passed in the scratch project.
- **Update check before release:** until `main` carries `skills/bmod-ai/bmod.toml`, `bmad setup` reports the module's update state as `could-not-check` (HTTP 404). That is expected and harmless.
- **CI pin:** the validator action is pinned to the v7.2.1 release commit (`5b9138e`), not `466d382`; the validator is identical in both.
- **Sources are read when a capability runs**, with `--resolve-sources --scope …`, not at activation with `--key core.knowledge_sources`: that call returns only the matching, active entries and resolves `path` targets.
