# AI Lifecycle

> A structured agentic team for the full AI/ML project lifecycle — a [BMad Method](https://github.com/bmad-code-org/bmad-method) v7 community module (`ai`).

Five specialist agents guide you through the full lifecycle (stages 0–9) — from raw domain research to production deployment. Works across paradigms — deep learning, gradient boosting (XGBoost/LightGBM), transformers, fine-tuning, classical ML, and hybrid approaches.

New here? Follow the [hands-on tutorial](docs/tutorial.md) — a worked fraud-detection example through all stages. Working in a restricted or offline network? See the [air-gapped & corporate guide](docs/air-gapped.md).

---

## Meet the Team

| Agent | Name | Role |
|-------|------|------|
| `ai-agent-domain-expert` | **Alex** | Researches the problem domain, frames the Research Thesis, writes the PRD, and audits upstream docs after each experiment cycle. |
| `ai-agent-data-engineer` | **Sam** | Performs EDA, characterizes data quality and distribution, and establishes a model-agnostic performance baseline. |
| `ai-agent-researcher` | **Maya** | Surveys the literature for similar work, selects the modelling paradigm and architecture, designs the experiment strategy, evaluates results against TECHSPEC tiers, and captures learnings. |
| `ai-agent-mlops-engineer` | **Kai** | Writes TECHSPEC contracts, builds data and training pipelines, adapts trained models for production, and runs the final deployment stage — goal confirmation, requirements, and serving implementation. |
| `ai-agent-experimentation-engineer` | **Jordan** | Executes training and fit runs, logs everything to the experiment tracker, and runs hyperparameter optimization. |

---

## Lifecycle at a Glance

```
[0]   Setup        bmad setup ai / ai-new-project
[1]   Research     Alex   — domain-research     → Domain Knowledge Base
[1.2] Literature   Maya   — literature-review   → Literature Review (optional)
[1.5] Ideation     Alex   — ideation            → Research Thesis + PRD
[2]   EDA          Sam    — eda                 → EDA Report + notebook
[3]   Architecture Maya   — architecture        → Architecture document
[4]   Design       Maya   — detailed-design     → INF-* + EXP-* tasks
[4.5] TECHSPEC     Kai    — techspec            → Pre-experiment contract
[5]   Infra        Kai    — infra               → Pipelines + eval harness
[6]   Experiment   Jordan — experiment          → Experiment Log + configs
[6.5] Results      Jordan — results            → Raw metrics, curves, comparisons
[7]   Analysis     Maya   — analysis            → Interpretation + lessons + next steps
      ├── [7.5]    Jordan — hparam (if needed)  → HPO report → back to [6]
      └── [8]      Alex   — revision-audit      → Revision Log → back to [4.5]
[9]   Deployment   Kai    — deployment          → Requirements + Report (when goal reached)

Anytime:
      Alex   — advise             Surface validated params from past experiments
      Alex   — sources            Connect Jira, Confluence, shares, internal MCP
      Kai    — decisions          Capture know-how and rejected alternatives
      Kai    — inference-pipeline Adapt model for production + V&V
```

---

## Getting Started

### Prerequisites

| Requirement | Notes |
|-------------|-------|
| [BMad Method](https://github.com/bmad-code-org/bmad-method) **v7.2.1+** (`core-tools`) | **Required.** Provides the `bmad` agent (setup, help, routing), `_bmad/` config and the shared scripts the agents run. Still on BMad v6? See [Staying on BMad v6](#staying-on-bmad-v6) |
| AI coding tool | Claude Code, Cursor, Cline, Antigravity, opencode or VS Code Copilot — see the [harness compatibility matrix](#harness-compatibility-matrix) |
| Node.js 22+ | For `npx skills` (the [Skills CLI](https://skills.sh/)) |
| [uv](https://docs.astral.sh/uv/) + Python 3.11+ | BMad and the agents run their helper scripts with `uv run` — `curl -LsSf https://astral.sh/uv/install.sh \| sh` |
| git | Used by `ai-new-project` to initialise the repo (the scaffold still works without it) |
| Docker *(optional)* | Only for building the training/serving images from Stage 5 onward |

### Install

From your project root, install BMad's core tools and this module with the Skills CLI:

```bash
npx skills add bmad-code-org/BMAD-METHOD/skills/core-tools --skill '*'
npx skills add avielbl/ai-lifecycle --skill '*'              # latest main
npx skills add avielbl/ai-lifecycle#v6.0.0 --skill '*'       # or pin a release
```

Or with BMad's installer, which wraps the same CLI:

```bash
npx bmad-method install -m method,avielbl/ai-lifecycle/skills
```

`--skill '*'` matters: it installs the `bmod-ai` module record beside the six skills, and `bmad setup` needs the record to see the module. Add `-a claude-code` (or `opencode`, `cursor`, `cline`, …) to pick the coding tool without a prompt. Offline or behind a firewall: install from a local checkout or an internal Git URL — see the [air-gapped guide](docs/air-gapped.md).

> **Review before use.** Skills run with your agent's permissions. The Skills CLI shows a security audit on install; the agents here only read and write project files, and run `uv` and the scripts shipped in their own folders.

### Set up (once per project)

In your coding tool, ask the `bmad` agent:

```
/bmad setup ai
```

It asks two questions — where lifecycle documents and the memory bank live (`output_folder`, default `{project-root}/docs`, shared with the team) and the [prompt flavor](#prompt-flavors) (`prompt_flavor`, personal) — and seeds the tracker settings silently. Answers land in BMad's layered TOML config: `_bmad/config.toml` (team, committed) and `_bmad/custom/config.user.toml` (personal, gitignored). Agents read them at every activation as `modules.ai.<key>` through `resolve_config.py`, so a change takes effect in the next session. Change any value later with the `bmad-customize` skill.

### Scaffold a new project (optional)

For brand-new projects:

```
/ai-new-project
```

It asks for the IDE, Python version, experiment tracker, data location, artifact registry, compute topology, the LLM for the project's analysis scripts, and an optional git remote, then creates `data/` (raw/processed/splits), `src/{package}/`, `tests/`, `notebooks/`, `configs/`, `scripts/` (helper scripts), `logs/`, `docs/` (lifecycle subfolders), an `imports/` export drop folder (gitignored — see [Connecting Internal Sources & Trackers](#connecting-internal-sources--trackers)), the seeded [memory bank](#project-memory-bank), a `pyproject.toml` (no dependencies yet), an empty `.venv` (`uv venv`), a git repo on `main` (plus optional `origin` remote — never auto-pushed), `configs/llm_config.yaml`, `configs/project_infra.yaml` (data location, artifact registry, compute topology), `docker/` training templates (`Dockerfile.train` + README), and IDE glue (`CLAUDE.md`, `.clinerules`, `AGENTS.md` for opencode, or `.github/copilot-instructions.md` + prompt files for VS Code Copilot — see the [harness compatibility matrix](#harness-compatibility-matrix)).

> **No packages are installed at scaffold time.** Dependencies are added in Ideation (Stage 1.5) and installed in Infrastructure (Stage 5) via `uv sync`.

### Find your next step

```
/bmad
```

`bmad` reads the module's routing and your project state, and names the next agent and capability. `bmad-party-mode` brings the whole team (the *Model Review Board*) into one discussion.

### Customize an agent

Each agent ships a `customize.toml` (name, icon, persona, principles, persistent facts, menu). Override any of it for the team in `_bmad/custom/<skill>.toml` or for yourself in `_bmad/custom/<skill>.user.toml` — no fork needed, and updates never overwrite it. For example, give Alex a standing fact and a house capability:

```toml
# _bmad/custom/ai-agent-domain-expert.toml
[agent]
persistent_facts = ["file:{project-root}/docs/standards/data-governance.md"]

[[agent.menu]]
code = "regulatory-check"
description = "Check the PRD against our model-risk policy"
prompt = "Read {project-root}/docs/standards/model-risk.md and check the PRD against it."
```

The `bmad-customize` skill writes and validates these files for you.

---

## Invoking Agents

### Harness compatibility matrix

The capability prompts are harness-neutral — only the invocation glue differs. The Skills CLI installs the skills where each tool looks for them, and `ai-new-project --ide <harness>` writes the matching glue files:

| Harness | Skills folder | Invocation | Rules file | MCP | Custom/local models | Caveats |
|---|---|---|---|---|---|---|
| **Claude Code** | `.claude/skills/` | `/ai-agent-<name>` slash commands | `CLAUDE.md` | yes | Anthropic models | — |
| **Antigravity** | `.agents/skills/` | slash commands | `.clinerules` | yes | bundled models | — |
| **Cline / Cursor** | `.agents/skills/` | ask for the skill by name, or paste its path | `.clinerules` | yes | custom OpenAI-compatible endpoints | — |
| **opencode** | `.agents/skills/` | native agent skills — ask for the skill by name | `AGENTS.md` | yes (`opencode.json`) | any provider — Ollama, OpenRouter, Azure, **any OpenAI-compatible endpoint** (best on-prem/air-gapped fit) | — |
| **VS Code Copilot (agent mode)** | `.agents/skills/` | `/ai-agent-<name>` prompt files in chat (`.github/prompts/*.prompt.md`) | `.github/copilot-instructions.md` (always-on) | yes | BYOK — official Ollama extension for local models | **agent mode hides models without tool-calling support**; BYOK availability is Copilot-plan-dependent |

### Claude Code

```
/ai-agent-domain-expert   → tell it which capability to run, e.g. "domain-research"
/ai-agent-data-engineer
/ai-agent-researcher
/ai-agent-mlops-engineer
/ai-agent-experimentation-engineer
```

Ask any agent for its menu to see its capabilities.

### Antigravity

Skills are discovered from `.agents/skills/`. Use slash commands directly.

### VSCode + Cline / Cursor

Ask for the skill by name, or reference it by path:

```
Follow the workflow in: .agents/skills/ai-agent-domain-expert/SKILL.md
Activate capability: domain-research
```

The `.clinerules` file generated by `ai-new-project` lists all agent paths for quick copy-paste.

### opencode

opencode discovers the agents natively from `.agents/skills/` and reads `AGENTS.md` at the project root for the stage order. Ask for a skill by name:

```
Use the ai-agent-domain-expert skill and activate domain-research.
```

Point opencode at any provider or OpenAI-compatible endpoint (vLLM/NIM/Ollama) via `opencode.json` — the strongest pairing for on-prem and air-gapped setups (see [docs/air-gapped.md](docs/air-gapped.md)).

### VS Code Copilot (native agent mode)

`ai-new-project --ide copilot` writes `.github/copilot-instructions.md` (always-on rules) plus one prompt file per agent under `.github/prompts/`, restoring slash-command UX in Copilot chat:

```
/ai-agent-domain-expert   → then: activate domain-research
```

Two caveats: agent mode only lists models with tool-calling support (relevant for local/BYOK models), and BYOK availability depends on your Copilot plan.

---

## Stages Reference

### Sequential Lifecycle

| Stage | Agent | Capability | Output |
|-------|-------|------------|--------|
| 1 | Alex (domain-expert) | `domain-research` | Domain Knowledge Base |
| 1.2 *(optional)* | Maya (researcher) | `literature-review` | Literature Review |
| 1.5 | Alex (domain-expert) | `ideation` | Research Thesis + PRD |
| 2 | Sam (data-engineer) | `eda` | EDA Report + notebook |
| 3 | Maya (researcher) | `architecture` | Architecture document |
| 4 | Maya (researcher) | `detailed-design` | Detailed Design (INF-* + EXP-* tasks) |
| 4.5 | Kai (mlops-engineer) | `techspec` | TECHSPEC contract |
| 4.6 *(optional)* | Kai (mlops-engineer) | `decisions` | DECISIONS document (first entries; keep adding anytime) |
| 5 | Kai (mlops-engineer) | `infra` | Pipelines + eval harness + tracker verification |
| 6 | Jordan (experimentation-engineer) | `experiment` | Experiment Log + archived configs |
| 6.5 | Jordan (experimentation-engineer) | `results` | Raw metrics, curves, comparison tables |
| 7 | Maya (researcher) | `analysis` | Interpretation + lessons + next steps |
| 7.5 *(conditional)* | Jordan (experimentation-engineer) | `hparam` | HPO report |
| 8 | Alex (domain-expert) | `revision-audit` | Revision Log + amended upstream docs |
| 9 *(when goal reached)* | Kai (mlops-engineer) | `deployment` | Deployment Requirements + Report |

### Anytime Capabilities

| Agent | Capability | When to Use |
|-------|------------|-------------|
| Alex (domain-expert) | `advise` | Before any experiment — surfaces validated params and dead ends from past work |
| Alex (domain-expert) | `sources` | Once per project — connects Jira, Confluence, shares and internal MCP servers as BMad knowledge sources |
| Kai (mlops-engineer) | `decisions` | During any experiment — captures know-how, rejected alternatives, and deferred questions |
| Kai (mlops-engineer) | `inference-pipeline` | After a model is accepted — adapts for production with V&V; also invoked as Phase C of Stage 9 `deployment` |

---

## Task Namespaces

Detailed Design (Stage 4) produces two task categories:

| Prefix | Executed By | Purpose |
|--------|-------------|---------|
| `INF-*` | Kai — `infra` | Infrastructure tasks — built once, reused across experiment cycles |
| `EXP-*` | Jordan — `experiment` | Experiment tasks — executed each cycle against the active TECHSPEC |
| `REV-*` | Next cycle | Generated by `revision-audit` for the following iteration |

---

## Experiment Tracking

| Tool | Best For |
|------|----------|
| [Weights & Biases](https://wandb.ai) | Teams, sweep UI, collaboration |
| [MLflow](https://mlflow.org) | Self-hosted, open-source, model registry |
| [ClearML](https://clear.ml) | Auto-capture, enterprise MLOps, HPO orchestration |

Pick one when `ai-new-project` scaffolds the project or at Architecture (Stage 3); it is stored as `modules.ai.experiment_tracker` (with `tracker_url` for self-hosted servers and `tracker_offline`), and wired in `infra` (Stage 5). Stage 5 **verifies connectivity** before the smoke test — on failure it warns, switches to the tool's offline store, records it in the Infra Log, and continues. It never hard-fails on a dead tracker; offline runs sync/import later (`wandb sync`, MLflow file store, `Task.import_offline_session`).

---

## Connecting Internal Sources & Trackers

Internal knowledge systems (Jira, Confluence, SharePoint, network shares, paper mirrors) are recorded once as BMad **knowledge sources** — `[core.knowledge_sources.<id>]` entries that every BMad skill can read — with two acquisition modes that produce **identical downstream artifacts**:

- **MCP-first.** Ask Alex for `sources`. Alex detects the MCP servers registered in your IDE, then asks whether additional **internal servers** exist — air-gapped networks often run their own MCP mirrors/gateways, so air-gapped never automatically means "no MCP". You supply the exact server name as registered in your IDE/MCP config; each source becomes a `kind = "mcp"` entry with the server in `tool` and its Jira projects, Confluence spaces or library in `target`. `bmad-customize` writes the entries to `_bmad/custom/config.toml` (team) or `config.user.toml` (personal).
- **Export fallback.** A source without a server becomes a `kind = "path"` entry pointing at the `imports/` drop folder (`jira/` CSV/XML exports, `confluence/` space exports, `sharepoint/` downloaded documents, `docs/` loose PDFs) or a mounted share. `imports/` is **gitignored by default** (except its README) — exports often contain sensitive data; the Domain Knowledge Base that cites them (by file path) is the committed artifact. SharePoint is export-only unless your org provides an MCP server.
- **Scoped reads.** `domain-research` and `advise` read `scope = ["research"]` sources, `literature-review` reads `["literature"]` ones (`resolve_config.py --resolve-sources --scope …`), and each research run confirms the targets before querying.
- **Air-gapped background folder.** In air-gapped mode, `domain-research` and `literature-review` also ask for a background folder of PDFs/reference files at **any path you name** — not only `imports/`.
- **Trackers:** `modules.ai.experiment_tracker`, `tracker_url` and `tracker_offline` (`auto` / `true` / `false`). `tracker_offline = "true"` (or a failed Stage 5 ping) routes runs to offline stores; Stage 6/6.5 read local stores transparently and record `offline:<run-dir>` task IDs. Credentials stay in env vars, never in config.

Reference: the `ai/internal-sources` help topic (ask `bmad`, or read [skills/bmod-ai/help/internal-sources.md](skills/bmod-ai/help/internal-sources.md)). Design history: [docs/design/integrations.md](docs/design/integrations.md). For the consolidated offline workflow (install, internal MCP, exports, offline trackers, local LLMs), see the [air-gapped & corporate guide](docs/air-gapped.md).

---

## LLM Configuration

### Agent model

Set in your IDE — not here. Any model supported by your IDE works.

### Script-level LLM calls

Some utility scripts call an LLM directly via `scripts/llm_client.py`, configured by `configs/llm_config.yaml` (written by `ai-new-project` from the provider and model you give it):

Two provider options are supported — pick whichever fits your setup (exactly one block active):

```yaml
# Option A — Anthropic API
provider: anthropic
model: <your-model-name>         # e.g. claude-sonnet-4-6
base_url: ~
api_key_env: ANTHROPIC_API_KEY

# Option B — OpenAI-compatible API (OpenAI, Ollama, vLLM, Azure, ...)
# provider: openai-compatible
# model: <your-model-name>       # e.g. gpt-4o, llama3.3
# base_url: http://localhost:11434/v1
# api_key_env: OPENAI_API_KEY
```

The API key lives in the env var — never in the config file.

Running a local model such as **Nemotron Super 49B** on vLLM/NIM? See ["Serving a local model" in the air-gapped guide](docs/air-gapped.md#serving-a-local-model-example-nemotron-super-49b) — launch flags, tool-parser setup, reasoning toggle, and harness pairing; the template `ai-new-project` fills (`skills/ai-new-project/assets/llm_config.yaml.template`) ships a ready-made Nemotron block.

---

## Prompt Flavors

The capability prompts ship in two flavors, selected by the `modules.ai.prompt_flavor` setting:

- **`standard`** (default) — the canonical prompts, written for frontier models (Claude Opus-class, GPT-5-class and better).
- **`guided`** — for mid-tier, small, or local models (e.g. served via Ollama/vLLM). Same stages, same artifacts, same review gates — with more explicit scaffolding: numbered micro-steps, literal copy-this output skeletons, enumerated closed choices, and pre-gate self-check checklists.

The flavor is a **personal setting**: `bmad setup ai` stores it in `_bmad/custom/config.user.toml` (gitignored), so teammates sharing one repo can each run the flavor matching their model. Mechanically, the canonical capability files never change — `guided` mode additionally loads an overlay from `<agent>/references/guided/<capability>.md` when one exists (currently: `ideation`, `architecture`, `techspec`, `experiment`), and falls back to the canonical file alone otherwise. Artifact names, paths, review gates, and the memory protocol are identical in both flavors.

To switch: ask `bmad-customize` to set `modules.ai.prompt_flavor` (personal), or edit `_bmad/custom/config.user.toml`. No reinstall needed; it applies from the next agent session.

---

## Key Principles

- **Set up first.** Run `bmad setup ai` before invoking any agent.
- **Review gates are hard stops.** After writing or editing any document, an agent stops, summarizes what changed, and waits for your explicit approval before the next step — no automatic stage chaining.
- **Agents ask, they don't guess.** On any dilemma with meaningful alternatives (paradigm, threshold, data assumption, scope), agents present the options with a brief recommendation and let you decide.
- **Scaffold, then install.** No package installation before Ideation; Ideation only records placeholders (`uv add --no-sync`). The first real install is `uv sync` when Kai runs `infra` (Stage 5).
- **TECHSPECs are contracts.** Lock them before training starts; amend them with a new revision.
- **HPO only after baseline confirmation.** HPO on a broken architecture wastes compute.
- **Run advise before every experiment.** Alex mines the memory bank — local and imported — so you don't repeat mistakes.
- **Memory outlives documents.** Every writing stage ends with a Memory Update that distills atomic facts into the project memory bank; agents start from its compact index instead of re-reading whole documents.
- **Document decisions as you go.** Kai captures rejected alternatives and know-how in DECISIONS.md — don't lose this context.
- **Fresh context window per agent.** Each agent is specialized — mixing stages in one session degrades quality.
- **Failed attempts are mandatory.** Infra Log and Analysis documents with no failures documented are incomplete.

---

## Project Memory Bank

Each project accumulates a file-based knowledge bank, seeded by `ai-new-project` (or by the first agent that writes to it) and shared by all five agents:

```
<output folder>/memory/
├── index.md            # one table row per entry — the ONLY bank file loaded at agent activation
├── entries/            # one markdown file per atomic fact (bg-*, fnd-*, les-*, res-*, dec-*, evo-*)
└── imports.yaml        # optional read-only references to other projects' banks
```

Six entry types: `background`, `finding`, `lesson`, `result`, `decision`, `evolution`. How it works:

- **Read.** On activation an agent loads only `index.md`. Capabilities retrieve the few relevant entries by type/tag (each < 20 lines) and follow `[[entry-id]]` links — never whole upstream documents for background knowledge.
- **Write.** Each writing capability ends with a mandatory **Memory Update** step that distills new atomic facts into `entries/` and appends one index row each. Capabilities write only their own types (e.g. `analysis` → `lesson` + `result`; `decisions` → `decision`; `revision-audit` → `evolution`).
- **Append-only.** Entries are never edited or deleted. Only `revision-audit` marks entries superseded (`superseded_by`) and, past ~200 index rows, compacts stale rows into `index-archive.md` — the cross-cycle evolution chain is preserved.
- **Cross-project reuse.** `imports.yaml` points at previous projects' banks (read-only). `advise` searches local + imported indexes; imported facts that become load-bearing are copied into the local bank (copy-on-use).

Lifecycle documents remain the authoritative long-form record — the bank holds the distilled, reusable facts. Protocol: the `ai/memory-bank` help topic. Full design: [docs/design/memory-bank.md](docs/design/memory-bank.md).

---

## CI/CD

[`.github/workflows/validate.yml`](.github/workflows/validate.yml) runs on every push to `main` and every pull request:

- **bmod files** — BMad's own manifest validator (`bmad-code-org/BMAD-METHOD`, pinned to the v7.2.1 release) checks the module record, member manifests, roster, routing, help topics and digest budget against the runtime that reads them.
- **script tests** — `pytest tests` (helper scripts, scaffold, and this repo's layout invariants in `tests/test_bmod_layout.py`).

---

## Updating the Module

`bmad setup` and `bmad status` compare your installed version with the latest on `main` and offer the update; after updating, `bmad setup` asks any new questions, moves customizations of renamed skills, and offers to remove retired ones. You can also update from the terminal:

```bash
npx skills update -p -y     # then ask bmad to run: bmad setup
```

A pinned install (`#v6.0.0`) stays on its tag; `bmad status` reports `pinned` and prints the command to move to a newer release. Offline: see [Updating the module offline](docs/air-gapped.md#updating-the-module-offline).

### Upgrading from 5.x

AI Lifecycle 6 needs BMad v7. Back up or commit `_bmad/` and your documents, install BMad v7 and this module as above, and run `bmad setup`. It retires 5.x's `ai-setup` skill (now `ai-new-project`) and offers `bmad migrate ai`, which carries your 5.x settings — output folder, tracker, prompt flavor, internal sources and MCP servers — from `_bmad/config.yaml` into BMad v7 config, and offers to remove the 5.x traces. Lifecycle documents and the memory bank keep their paths.

### Staying on BMad v6

The 5.x line stays on the [`v5`](https://github.com/avielbl/ai-lifecycle/tree/v5) branch. Install it with BMad's v6 installer, pinned so updates never jump to 6.x:

```bash
npx bmad-method@6 install --directory . --modules bmm \
  --custom-source https://github.com/avielbl/ai-lifecycle@v5.1.1 --tools claude-code --yes
```

---

## Versioning

- `v6.0.0` — **BMad v7 community module.** Ships as a `bmod` module (`skills/bmod-ai` record + six skills) installed with `npx skills add avielbl/ai-lifecycle --skill '*'` and set up with `bmad setup ai`; `module.yaml`, `module-help.csv`, `marketplace.json` and the `ai-setup` skill are gone. **Setup** asks two questions (`output_folder`, personal `prompt_flavor`); tracker settings are silent defaults. **`ai-new-project`** replaces `ai-setup new-project` (renamed in `retired.toml`), takes the scripts' LLM provider/model as flags, and seeds the memory bank. **Agents** follow BMad v7's agent shape: `customize.toml` (persona, principles, menu) with team/personal overrides in `_bmad/custom/`, capability files in `references/`. **Internal sources** move to BMad `core.knowledge_sources`, recorded by Alex's new `sources` capability and read by scope. **Help** comes from `bmad`'s routing digest plus `ai/lifecycle`, `ai/memory-bank` and `ai/internal-sources` topics; the five agents form the *Model Review Board* for `bmad-party-mode`. **Upgrade** with `bmad migrate ai`. **Fixes:** domain-expert capabilities wrote to core's `_bmad-output` instead of the module's output folder, and several capability files hardcoded `docs/`. Helper scripts declare their own dependencies (PEP 723) and run from the skill folder. CI runs BMad's manifest validator and pytest. Requires BMad v7.2.1+; the 5.x line continues on the `v5` branch.
- `v5.1.1` — **Flavor evaluation redesigned as a local two-run campaign** (`docs/design/flavor-evaluation.md`): both arms run on the module owner's dev machine — arm A drives Claude Code on the baseline profile, arms B/C drive opencode against Nemotron Super 49B deployed through Vertex AI Model Garden, the campaign's only provisioned resource. Validates the guided/standard mechanism directly on the motivating model instead of a capability proxy; the harness confound is documented and the in-network rerun stays a `base_url` swap to a local vLLM host. Docs only — no module behavior change.
- `v5.1.0` — **Prompt flavors**: `standard` / `guided` selected per-user via `ai_prompt_flavor` (asked at BMad install); guided overlays for ideation, architecture, techspec, and experiment add literal artifact skeletons, closed choices, and pre-gate checklists for mid-tier/local models — canonical capability files remain the single source of truth. **Harness support**: `--ide opencode` (AGENTS.md, native SKILL.md discovery) and `--ide copilot` (`.github/copilot-instructions.md` + per-agent `.prompt.md` wrappers); harness compatibility matrix; harness-neutral capability wording. **Local-model serving docs**: Nemotron Super 49B example in the air-gapped guide (vLLM flags, tool parser, reasoning toggle) and `llm_config` template. **Flavor evaluation plan** (`docs/design/flavor-evaluation.md`): API-only arms validating the guided/standard mechanism; model-specific verification runs in-network via the reusable rig.
- `v5.0.0` — Full-lifecycle release (stages 0–9). **Stage 9 Deployment**: joint goal-attainment gate → requirements elicitation → serving implementation with V&V. **Project Memory Bank**: shared per-project knowledge bank (`memory/index.md` + six typed atomic entry kinds with `[[entry-id]]` links), mandatory Memory Update steps across writing capabilities, `advise` rewritten as an index-first query, append-only entries with supersede/compaction owned by `revision-audit`, cross-project imports via `imports.yaml`. **Stage 1.2 Literature Review** (Maya) with cross-article comparison matrix and handoff back to the Domain KB. **EDA executed notebook**: `notebooks/eda_report.ipynb` built programmatically and executed headlessly alongside the markdown report. **Scaffold env + cloud**: `uv venv`, `git init` + optional remote (never auto-pushed), `configs/project_infra.yaml`, `docker/Dockerfile.train` templates (Vertex AI / ClearML / generic). **Integrations**: MCP-first internal sources with export/drop-folder fallback and internal air-gapped MCP support; tracker verification in Stage 5 with offline fallback. **Conventions**: hard review gates and ask-don't-guess across all agents; model-agnostic defaults (no preset model names); installer-owned setup keys never re-asked by `configure`. New docs: hands-on tutorial and air-gapped guide.
- `v4.1.0` — Renamed MLOps Developer and Experimentation Engineer personas for role clarity. Restructured experiment output into per-experiment folders with dedicated `results` and `decisions` capabilities; merged retrospective into analysis and dropped numeric prefixes. Added `package.json` for npm/registry distribution with environment-specific install examples (GitHub, Artifactory, local path). Repaired broken file references across skills. Updated docs to use BMad installer instead of git submodules.
- `v4.0.0` — Renamed from `bmad-dl-lifecycle` to `ai-lifecycle`. Module code `ai`. Broadened from deep learning to all AI/ML paradigms. Agents renamed to `ai-agent-*` with assigned personas (Alex, Sam, Maya, Kai, Jordan). `ai-setup` skill absorbs scaffold and module configuration.
- `v3.0.0` — Agent-based architecture. Five domain specialists replace per-skill approach. Memory added to Domain Expert, Researcher, Developer.
- `v2.1.0` — Scaffold (Stage 0): automated project scaffolding with uv.
- `v2.0.0` — Split infra + experiment. HPO (Stage 7.5). W&B/MLflow/ClearML integration.
- `v1.2.0` — Knowledge flywheel: advise, techspec.
- `v1.0.0` — Initial release.

---

## License

[MIT](LICENSE)
