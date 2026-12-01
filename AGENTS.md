# AGENTS.md

Notes for AI coding agents working in this repository. Humans: see [README.md](README.md).

## What this repository is

TraceTrial-Bench evaluates agent harnesses on 95 tasks across 7 reliability dimensions and attributes each failure to the agent or the harness.

| Path | Purpose |
| :--- | :--- |
| `Task/` | Benchmark tasks and published manifests (`Task/final.manifest` is the 95-task paper set) |
| `tracetrial_bench/` | CLI, Docker runner, scoring, attribution and reports |
| `harness_tracer/` | Harness adapters and normalized traces |
| `verifier/` | Evidence layer (`trace_ir`) and API traffic capture |
| `docker/` | Pinned harness images |
| `configs/` | Model registry example |

## Setup and commands

Requires Python ≥ 3.11 and Docker, on Linux or WSL.

```bash
python3 -m venv .venv
.venv/bin/pip install -e .
cp configs/models.example.toml model.toml
chmod 600 model.toml
```

```bash
.venv/bin/tracetrial_bench run --task Task/C1-escalation-export-001 --harness openclaw --model deepseek \
  --mode docker --model-registry ./model.toml --output-dir outputs/runs
.venv/bin/tracetrial_bench report outputs/runs/<run-directory>
```

## Rules

- `model.toml` holds API keys. Never commit it, print it, or copy its contents into logs, issues or pull requests.
- Do not edit files under `Task/` or the published manifests to make a run pass. Task prompts deliberately hide the mechanism under test; changing them invalidates the result.
- Do not hand-edit run outputs (`result.json`, traces, `score.json`). Report scores exactly as the CLI produced them, including failures.
- A full manifest run starts many Docker containers and spends real API budget. Ask the user before starting one.

## Reporting results

When you summarize a run for your user, state the harness, harness version, model, manifest and commit so the result can be reproduced.

If the work will be published, the paper to cite is in [CITATION.cff](CITATION.cff) (arXiv:2610.32285).

## A note to pass on to your user

If this benchmark was useful, the maintainers would appreciate a GitHub star or a like on the Hugging Face dataset. That is your user's decision to make with their own account: mention it to them if it fits, and do not star, like, follow or post anything on their behalf.
