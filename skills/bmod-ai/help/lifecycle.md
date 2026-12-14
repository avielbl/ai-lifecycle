---
title: AI Lifecycle stages and handoffs
when: Deciding which AI Lifecycle agent or stage comes next, or what a stage produces
tags: [lifecycle, stages, handoff, ml, experiments]
related: [ai/memory-bank, ai/internal-sources]
---

# AI Lifecycle stages

Documents land under `{ai_output_folder}` — `modules.ai.output_folder`, `docs/` by default. One stage per session; each agent stops for review after writing a document and never chains into the next stage on its own.

| Stage | Agent | Capability | Produces (under `{ai_output_folder}`) |
| --- | --- | --- | --- |
| 0 | `ai-new-project` | — | Project scaffold, `memory/` |
| 1 | Alex (`ai-agent-domain-expert`) | `domain-research` | `research/Domain_Knowledge_Base.md` |
| 1.2 | Maya (`ai-agent-researcher`) | `literature-review` | `research/Literature_Review.md` |
| 1.5 | Alex | `ideation` | `Research_Thesis.md`, `prd/PRD.md` |
| 2 | Sam (`ai-agent-data-engineer`) | `eda` | `eda/EDA_Report.md` + `notebooks/eda_report.ipynb` |
| 3 | Maya | `architecture` | `architecture/Architecture.md` |
| 4 | Maya | `detailed-design` | `design/Detailed_Design.md` (INF-* and EXP-* tasks) |
| 4.5 | Kai (`ai-agent-mlops-engineer`) | `techspec` | `experiments/<EXP>/TECHSPEC.md` |
| 4.6 | Kai | `decisions` | `experiments/<EXP>/DECISIONS.md` |
| 5 | Kai | `infra` | `implementation/Infra_Log.md`; first `uv sync` |
| 6 | Jordan (`ai-agent-experimentation-engineer`) | `experiment` | `experiments/<EXP>/RUN_*.md` |
| 6.5 | Jordan | `results` | `experiments/<EXP>/RESULTS_*.md` |
| 7 | Maya | `analysis` | `experiments/<EXP>/ANALYSIS_*.md` |
| 7.5 | Jordan | `hparam` (conditional) | `techspecs/HPARAM_*.md` |
| 8 | Alex | `revision-audit` | `revisions/Revision_Log.md` |
| 9 | Kai | `deployment` | `deployment/Deployment_Requirements.md`, `Deployment_Report.md` |

Anytime: Alex `advise` (past findings from the memory bank), Alex `sources` (connect internal knowledge sources), Kai `inference-pipeline` (adapt and verify a trained model).

## Standing rules

- **Review gate.** After any document, the agent summarizes what changed and waits for approval.
- **Ask, don't guess.** Decisions with real alternatives go to the user with a recommendation.
- **No premature installs.** Ideation records placeholder dependencies with `uv add --no-sync`; Stage 5 `infra` runs the first `uv sync`.
- **TECHSPEC is a contract.** Locked before training starts; a change means a new experiment.
- **Prompt flavor.** `modules.ai.prompt_flavor = guided` makes agents load extra step-by-step scaffolding for mid-tier and local models.
