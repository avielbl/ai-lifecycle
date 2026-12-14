# Air-Gapped & Corporate Environments

The module treats offline and restricted-network operation as a first-class mode, not a degraded one: every stage produces identical artifacts whether sources are queried live or read from exports, and whether trackers are online or offline. This guide consolidates everything you need. Full design rationale: [design/integrations.md](design/integrations.md).

## Installing without internet

AI Lifecycle 6 runs on BMad v7, which installs skills with the [Skills CLI](https://skills.sh/) and runs its helper scripts with `uv`. Inside the isolated network you need:

| Need | Why | Typical source |
|---|---|---|
| Node.js 22+ and the npm packages `skills` (and optionally `bmad-method`) | `npx skills add` installs the skill folders | internal npm registry (Artifactory or similar) |
| `uv` and Python 3.11+ | BMad's `_bmad/scripts/*.py` and this module's helpers run with `uv run` | binary copy; set `UV_PYTHON_DOWNLOADS=never` to use a system Python 3.11 |
| A PyPI mirror | the helper scripts declare their own dependencies (numpy, scikit-learn, matplotlib, pillow, nbformat), and Stage 5 runs `uv sync` | `UV_INDEX_URL=https://artifactory.example.com/api/pypi/pypi/simple` |
| BMAD-METHOD and ai-lifecycle | the skills themselves | internal Git server mirrors, or local checkouts |

Install from a local checkout or an internal Git URL (any Git URL or path works; append `#v6.0.0` to a URL to pin a tag):

```bash
npx skills add /path/to/BMAD-METHOD/skills/core-tools --skill '*' -a claude-code -y
npx skills add /path/to/ai-lifecycle --skill '*' -a claude-code -y
# or: npx skills add https://git.example.internal/mirrors/ai-lifecycle.git --skill '*' -a claude-code -y
```

Then, in your coding tool, ask `bmad` to run `bmad setup ai`. `--skill '*'` matters: it installs the `bmod-ai` record beside the skills, and without the record `bmad setup` cannot see the module. Use `-a opencode`, `-a cline`, `-a cursor` and so on for other harnesses (they share `.agents/skills/`).

`bmad setup` checks for updates against the module's `update_source` on GitHub. Offline it reports `could-not-check` for the module and carries on; nothing fails.

**Still on BMad v6?** Stay on AI Lifecycle 5: keep the `v5` branch (or the `v5.1.1` tag) on your internal server and install it with BMad's v6 installer, `npx bmad-method@6 install --custom-source <internal-git-url>@v5.1.1`. Move to 6.0.0 once BMad v7 and the prerequisites above are available internally; `bmad migrate ai` carries your v5 settings over.

## Internal MCP servers — air-gapped ≠ no MCP

Air-gapped networks often run their **own** MCP servers: an internal Atlassian gateway, an arXiv mirror, a filesystem server over a document share. The module never assumes offline means export-only.

Ask Alex for `sources` (`/ai-agent-domain-expert` → `sources`). After detecting the MCP servers your IDE already has, Alex **always asks**: *"Are there other or internal MCP servers I can't see?"* For each one, give:

- the **exact server name as registered in your IDE/MCP config** (e.g. `internal-arxiv-mirror`), never a guessed or normalized name, and
- **which source it serves** (Jira, Confluence, a document share, a paper mirror, …).

Each source becomes a BMad `[core.knowledge_sources.<id>]` entry (`kind = "mcp"`, the server in `tool`), written by `bmad-customize` to `_bmad/custom/config.toml`. `domain-research` and `advise` query `scope = ["research"]` sources live, and `literature-review` queries `["literature"]` ones. Sources without a server become `kind = "path"` entries pointing at the export folders below. The `ai/internal-sources` help topic has the full mapping.

## Export drop-folder + background folders

Any source with no MCP server uses `{project-root}/imports/` — produced on the connected corporate network and carried across by whatever transfer mechanism you have:

```
imports/
  jira/          # CSV/XML exports (Issue Navigator → Export), one file per JQL query
  confluence/    # space exports (HTML/XML zip, unzipped) or individual page PDFs
  sharepoint/    # downloaded documents (PDF/DOCX/XLSX), keeping library structure
  docs/          # loose PDFs, specs, datasheets from network shares
  MANIFEST.md    # optional: what each export contains and when it was pulled
```

`imports/` is **gitignored by default** (except its README) — exports often contain sensitive data; the Domain Knowledge Base that cites them (by file path, e.g. `imports/jira/postmortems-2025.csv`) is the committed artifact. Research agents inventory each `path` source first and **pause with export instructions** if they are empty and no MCP source is configured — they never silently continue web-only.

**Background folders:** in air-gapped mode, `domain-research` and `literature-review` additionally ask for a folder of PDFs/reference files at **any path you name** — a mounted share works fine; you are not restricted to `imports/`.

## Offline experiment trackers

Set `modules.ai.tracker_offline = "true"` with the `bmad-customize` skill (or leave the default `auto` — a failed connectivity ping at Stage 5 has the same effect). Stage 5 **warns, switches to the tool's offline store, records it in the Infra Log, and continues** — it never hard-fails on an unreachable tracker:

| Tracker | Offline mode | Sync later |
|---------|-------------|------------|
| W&B | `WANDB_MODE=offline` | `wandb sync <run-dir>` |
| MLflow | `tracking_uri: file:./mlruns` | point the client at the server |
| ClearML | `Task.set_offline(True)` | `Task.import_offline_session(...)` |

Stages 6/6.5 read the local stores transparently and record `offline:<run-dir>` task IDs — the RUN and RESULTS documents are identical to online mode. Self-hosted servers inside the network are supported via `modules.ai.tracker_url`; credentials always live in env vars (`WANDB_API_KEY`, `MLFLOW_TRACKING_TOKEN`, `CLEARML_API_*`), never in config files.

## Local LLMs for analysis scripts

The agents themselves run on whatever model your IDE provides. Utility scripts that call an LLM programmatically (`scripts/llm_client.py`) are configured in `configs/llm_config.yaml`, which supports any **OpenAI-compatible** endpoint — including fully local ones:

```yaml
# Ollama
provider: openai-compatible
model: llama3.1:70b
base_url: http://localhost:11434/v1
api_key_env: OLLAMA_API_KEY   # any non-empty string; Ollama ignores it

# vLLM (self-hosted)
# provider: openai-compatible
# model: meta-llama/Llama-3.1-70B-Instruct
# base_url: http://localhost:8000/v1
# api_key_env: VLLM_API_KEY
```

Pick `openai-compatible` as the LLM provider when `ai-new-project` scaffolds the project; the template it fills (`ai-new-project/assets/llm_config.yaml.template`) ships ready-made blocks for Ollama, vLLM, Azure, and others.

## Serving a local model (example: Nemotron Super 49B)

A worked example for running the whole lifecycle — agents *and* scripts — against one on-prem model. [Llama-3.3-Nemotron-Super-49B-v1.5](https://huggingface.co/nvidia/Llama-3_3-Nemotron-Super-49B-v1_5) is a strong fit: post-trained for reasoning, tool calling, and instruction following, 128K context, single-GPU-class serving, OpenAI-compatible either way you serve it.

### vLLM (≥ 0.9.2)

Function calling needs the **tool parser that ships in the model repo** — without it the agents' tool calls won't be parsed:

```bash
git clone https://huggingface.co/nvidia/Llama-3_3-Nemotron-Super-49B-v1_5  # or carry across

python3 -m vllm.entrypoints.openai.api_server \
  --model Llama-3_3-Nemotron-Super-49B-v1_5 \
  --served-model-name "Llama-3_3-Nemotron-Super-49B-v1_5" \
  --trust-remote-code \
  --host 0.0.0.0 --port 8000 \
  --enable-auto-tool-choice \
  --tool-parser-plugin "Llama-3_3-Nemotron-Super-49B-v1_5/llama_nemotron_toolcall_parser_no_streaming.py" \
  --tool-call-parser "llama_nemotron_json"
```

Add `--tensor-parallel-size`, `--max-model-len`, and `--gpu-memory-utilization` to match your hardware (the model card shows a full reference command). Requires vLLM ≥ 0.9.2.

### NIM alternative

NVIDIA NIM serves the same model as a prebuilt container with tool calling wired in — also OpenAI-compatible, so nothing downstream changes. Use it if your org standardises on NIM; use bare vLLM if you want full control of flags.

### Reasoning toggle

Nemotron reasons **by default**; disable it by putting `/no_think` in the system prompt. Recommended split:

- **Reasoning ON (default)** — judgment-heavy stages: `ideation`, `architecture`, `techspec`, `analysis`, deployment Phase A.
- **Reasoning OFF (`/no_think`)** — mechanical stages: results collection, memory index updates, scaffolding — cuts latency and tokens with nothing lost.

The system prompt is controlled by your harness (opencode/Cline model settings), not by this module — set the toggle there.

### Harness pairing

- **opencode** (recommended): point `opencode.json` at the vLLM/NIM endpoint — any OpenAI-compatible URL works, and opencode consumes this module's skills natively.
- **Cline / Cursor**: configure a custom OpenAI-compatible base URL in the model settings.
- **VS Code Copilot (agent mode)**: only viable if your BYOK provider exposes the served model's tool calling — agent mode hides models without tool-calling support, and BYOK is plan-dependent.

### Scripts

`configs/llm_config.yaml` reuses the same endpoint — the `llm_config.yaml.template` in `ai-new-project/assets/` ships a ready-made Nemotron block (`provider: openai-compatible`, `base_url: http://<vllm-host>:8000/v1`).

### Prompt flavor

For mid-size models like this one, the **guided prompt flavor** (more explicit step-by-step scaffolding) is the recommended starting point: answer `guided` when `bmad setup ai` asks, or set `modules.ai.prompt_flavor = "guided"` (personal) with `bmad-customize`. See [design/prompt-flavors.md](design/prompt-flavors.md).

## Memory bank and scaffold — nothing to do

The per-project memory bank is plain markdown on the filesystem — zero dependencies, fully offline. `imports.yaml` cross-project references work over local mounts and shared network folders. Scaffolding (`ai-new-project`) degrades gracefully too: `git init` and `uv venv` run locally, no packages are installed, and the git remote is optional and never pushed.

## Updating the module offline

Carry each release across as an incremental Git bundle built from the last version your internal server has, then push it there:

```bash
# connected side
git bundle create ai-lifecycle.bundle <last-internal-tag>..main v5 --tags
# internal side, in a clone of the internal repository
git fetch /media/ai-lifecycle.bundle 'refs/heads/*:refs/remotes/bundle/*' --tags
git merge --ff-only bundle/main && git push origin main --tags
git push origin bundle/v5:refs/heads/v5
```

Then, in each project, re-run the same `npx skills add <internal source> --skill '*'` you installed from (or `npx skills update -p -y`), and ask `bmad` to run `bmad setup`. Setup asks only new questions, moves `_bmad/custom/` overrides of renamed skills, offers to remove retired ones (5.x's `ai-setup`), and offers `bmad migrate ai` when a project still carries 5.x settings.
