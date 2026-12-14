---
name: ai-new-project
description: 'Scaffolds a new AI/ML project in place: uv project, git, experiment tracker, data and compute config, IDE glue, LLM config and the lifecycle memory bank. Use when the user says "new ML project", "scaffold a project", "start an AI project" or "set up the project structure".'
---

# New AI/ML Project

You scaffold an AI/ML project in the current folder so the AI Lifecycle agents can start at Stage 1. The scaffold installs **no packages**: `pyproject.toml` starts empty, and dependencies are first installed at Stage 5 (`infra`). Never run `uv sync`, `uv add`, `pip install` or the like here.

Run headless when the caller says so or no person is present: take every value from the arguments, default the rest, and ask nothing.

## On activation

- `{project-root}` is the nearest folder containing `_bmad/`, from the working directory upward; with none, the working directory.

1. Config: `uv run "{project-root}/_bmad/scripts/resolve_config.py" --project-root "{project-root}" --key modules.ai.output_folder --key modules.ai.experiment_tracker`. Bind `{ai_output_folder}` to `output_folder` with `{project-root}` filled in (default `{project-root}/docs`) and `{ai_tracker}` to `experiment_tracker` (default `none`). Script not found: BMad is not set up here. Say that the scaffold still works, and that after it the user should run the `bmad` skill's `setup ai` (installing the agents first if needed, the way `{skill-root}/bmod.toml` says this skill was installed). Use the defaults.
2. Customization: `uv run "{project-root}/_bmad/scripts/resolve_customization.py" --skill "{skill-root}" --project-root "{project-root}" --key workflow`; on any failure use no customization. Run each entry of `{workflow.activation_steps_prepend}`, hold every entry of `{workflow.persistent_facts}` as fact for the run, then run each entry of `{workflow.activation_steps_append}`.

## 1. Collect the details

Ask for everything in one message, with defaults in brackets. Skip whatever the user already gave inline (for example `ai-new-project --ide claude-code --tracker mlflow`).

- **IDE**: `claude-code`, `cline`, `cursor`, `antigravity`, `opencode` or `copilot`. Default: the harness you are running in.
- **Python version**: default `3.11`.
- **Experiment tracker**: `wandb`, `mlflow`, `clearml` or `undecided`. Default: `{ai_tracker}` when it is set and not `none`, else `undecided`. The choice can change at Stage 3 (architecture).
- **Data location**: `local`, `s3`, `gcs`, `azure-blob` or `nfs`, plus an optional URI or path. Default: `local`.
- **Artifact registry**: `tracker-native`, `s3`, `gcs` or `local`, plus an optional URI. Default: `tracker-native` with a tracker, else `local`.
- **Compute**: `same-machine`, `remote-gpu` or `cloud-managed`. Default: `same-machine`. For `cloud-managed`, also the service: `vertex-ai`, `clearml` or `generic`.
- **LLM for the project's analysis scripts** (`configs/llm_config.yaml`, read by `scripts/llm_client.py`): provider `anthropic` or `openai-compatible` (a local or internal endpoint such as vLLM or Ollama), and the model name. Default: `anthropic`, with the model left as a placeholder.
- **Git remote** for `origin`, or `none`. Default: `none`. It is never pushed.

## 2. Scaffold

Run from `{project-root}`:

```bash
uv run "{skill-root}/scripts/init_project.py" --ide {ide} --tracker {tracker} --python-version {python_version} --data-location {data_location} --artifact-registry {artifact_registry} --compute {compute} --llm-provider {llm_provider} --output-folder "{output_folder_rel}" --git-remote {git_remote} --yes
```

`{output_folder_rel}` is `{ai_output_folder}` relative to `{project-root}` (default `docs`). Add `--llm-model`, `--compute-service`, `--data-uri` and `--artifact-uri` when the user gave them. A non-zero exit: show the error and stop.

The script writes the folders (`data/`, `src/`, `notebooks/`, `configs/`, `models/`, `outputs/`, `imports/`), the uv project and an empty `.venv`, `.gitignore`, `configs/llm_config.yaml`, `configs/project_infra.yaml`, `docker/` training templates, the IDE glue (`CLAUDE.md`, `.clinerules`, `AGENTS.md` or Copilot prompt files), helper scripts in `scripts/`, and a seeded memory bank at `{ai_output_folder}/memory/` (`index.md` and `imports.yaml`, never overwritten). It then runs `git init -b main` and commits the scaffold.

## 3. Hand off

Report what was created, including the git state and, when a remote was set, the `git push -u origin main` command to run.

- When the user chose a tracker and `{ai_tracker}` differs from it, offer to record it as the project default (`modules.ai.experiment_tracker`, and `modules.ai.tracker_url` for a self-hosted server) through the `bmad-customize` skill, so Kai and Jordan read it.
- When the script said the agents are not installed, give its install command, then `bmad setup ai`.
- To import another project's memory bank, add it to `{ai_output_folder}/memory/imports.yaml`.

Close with: "Next: talk to Alex (`ai-agent-domain-expert`) and run `domain-research` to start Stage 1." Then run `{workflow.on_complete}` when it is set. A headless run ends with one JSON object holding `project_root`, `ide`, `tracker`, `memory_bank` and `git_remote`.
