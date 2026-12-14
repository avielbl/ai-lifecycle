# Capability: Revision Audit

## Overview
Audits and amends all upstream lifecycle documents at the end of an experiment cycle. Ensures the Research Thesis, PRD, Architecture, and Detailed Design remain consistent with what was actually learned — whether the experiment succeeded, partially succeeded, or failed.

## When to Use
After `ai-agent-researcher analysis` has concluded an experiment cycle. Every completed cycle — successful or not — warrants a Revision Audit before starting the next one.

## Phase 1: Gather Experiment Outcomes
Read:
1. `{ai_output_folder}/experiments/{ID}/ANALYSIS_{timestamp}.md` — the most recent analysis report
2. `{ai_output_folder}/experiments/{ID}/TECHSPEC.md` — the contract that governed the cycle
3. `{ai_output_folder}/Research_Thesis.md` — the current hypothesis

Confirm with the user: "Which experiment cycle are we auditing? Should I cover all upstream docs or specific ones?"

## Phase 2: Audit Each Upstream Document

**Research Thesis (`{ai_output_folder}/Research_Thesis.md`)**
- Does the Active Hypothesis still hold? Should it be refined or replaced?
- Are Domain Failure Costs still accurate given experiment findings?
- Add the experiment outcome to the **Hypothesis History** section (mandatory).

**PRD (`{ai_output_folder}/prd/PRD.md`)**
- Do any functional requirements need updating based on what was learned?
- Were any requirements revealed as infeasible at current scale or with available data?

**Architecture (`{ai_output_folder}/architecture/Architecture.md`)**
- Were architectural/paradigm assumptions validated or invalidated?
- Should the model family (DL, gradient boosting, ensemble, etc.) be revisited?

**Detailed Design (`{ai_output_folder}/design/Detailed_Design.md`)**
- Should any INF-* or EXP-* tasks be retired, amended, or added for the next cycle?

## Phase 3: Write Amendments
Amend each document in place. Keep amendments minimal and focused — only change what the experiment evidence directly supports. Do not refactor documents; only update what changed.

**Ask, don't guess:** where the evidence supports more than one plausible amendment (e.g., refine vs reject the hypothesis), present the options with a brief recommendation and let the user decide.

## Phase 4: Revision Log
Produce `{ai_output_folder}/revisions/Revision_Log.md` (or append to it if it exists) containing:
- **Cycle ID:** Which experiment cycle this covers
- **Thesis Status:** hypothesis confirmed / refined / rejected
- **Documents Amended:** list with a one-line summary of each change
- **Next Cycle Hypothesis:** the updated starting hypothesis for the next iteration

## Phase 5: Handoff
**Review Gate:** Stop after writing the amendments and Revision Log. Present a concise summary of every change made, ask the user to review and comment, and wait for explicit approval before recommending the next step — never start it automatically.

**Memory Update (mandatory, after approval):** Distill new atomic facts from the Revision Log into `{ai_output_folder}/memory/entries/` using the entry template — `evolution` entries (why each upstream document changed; the cross-cycle reasoning chain) — and append one index row each to `{ai_output_folder}/memory/index.md`. Write only facts a future cycle would need; link back to the source document. In addition, you are the **only** capability with supersede and compaction rights:
- **Supersede contradicted entries:** for each existing bank entry this cycle's evidence contradicts, write the replacement entry, then set the old entry's frontmatter to `status: superseded` and `superseded_by: <new-id>` (never rewrite its body or delete it), and strike through its hook in `index.md` (`~~hook~~`).
- **Compaction:** if `index.md` exceeds ~200 rows, move superseded/stale rows into `{ai_output_folder}/memory/index-archive.md` (searchable on demand, never loaded at activation). Entry files are never deleted.

Point to the Revision Log. Then based on thesis status:
- **Hypothesis refined** (not rejected): return to **TECHSPEC** (`ai-agent-mlops-engineer`, capability: `techspec`) for the next experiment cycle with the updated hypothesis.
- **Hypothesis rejected**: return to **Architecture** (`ai-agent-researcher`, capability: `architecture`) to reconsider the paradigm or model family.
- **Hypothesis confirmed** (success criteria met): proceed to **Inference Pipeline** (`ai-agent-mlops-engineer`, capability: `inference-pipeline`) for production deployment.
