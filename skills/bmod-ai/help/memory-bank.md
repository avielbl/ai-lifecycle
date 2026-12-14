---
title: AI Lifecycle memory bank protocol
when: Reading, writing, or auditing entries in the shared project memory bank
tags: [memory, lessons, findings, decisions, advise]
related: [ai/lifecycle]
---

# Memory bank protocol

The bank lives at `{ai_output_folder}/memory/`: `index.md` (one table row per entry), atomic entry files under `entries/`, and `imports.yaml` (read-only references to other projects' banks). Every agent of the team shares it.

## Reading

- **Activation:** read `memory/index.md` and nothing else from the bank. A missing index means a fresh project.
- **Retrieval:** when a capability names entry types or tags, scan the index and read only the matching `entries/*.md` files (typically 3–10). Follow `[[entry-id]]` links at most one hop.

## Writing

Only where a capability has a **Memory Update** step, and only that step's entry types.

- **First write:** if `memory/` does not exist yet, create `memory/entries/`, an `index.md` holding only the header row below, and an `imports.yaml` containing `imports: []`.
- **Types and id prefixes:** `background` (`bg-`), `finding` (`fnd-`), `lesson` (`les-`), `result` (`res-`), `decision` (`dec-`), `evolution` (`evo-`).
- **One entry, one fact:** atomic and reusable, at most 15 lines. Longer content stays in the lifecycle document and the entry links to it.
- **Entry file:** `entries/{id}-{slug}.md` with frontmatter `id`, `type`, `stage`, `exp_id`, `tags`, `date`, `status: active`, `superseded_by: null`; body `**Fact:**`, `**Why:**`, `**Links:**` (`[[entry-id]]` references plus a `Source:` pointer to the source document).
- **Index row:** `| id | type | stage | exp | tags | hook |`, hook at most 100 characters.
- **Append-only:** never edit or delete an entry. Only `revision-audit` marks one superseded, and only it compacts the index (past ~200 rows, stale rows move to `index-archive.md`).
