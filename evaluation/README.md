# Evaluation

Deterministic evaluation suite for the compliance gap analysis system.

## Contents

| File | Purpose |
|---|---|
| `eval_run.py` | The evaluation script. Generates outputs for the 50 gold-set queries with Gemma 2-2B + BGE-large, then computes two deterministic metrics. |
| `evaluation-goldset.md` | The 50-query gold set, with acceptable chunk_ids, expected gap status, and per-query verification notes for each query. |
| `COLAB_INSTRUCTIONS.md` | Step-by-step guide for running the generation phase on Colab GPU (the practical option for ≤16 GB hardware). |

## What the script measures

Two deterministic metrics, no LLM-as-judge:

1. **Recall@5** — Of the gold's acceptable chunk_ids for a query, what fraction appear in BGE's top-5 retrieved chunks. Computed per side (law / policy) at article-level granularity.
2. **Citation accuracy** — Of the citations the system emits in its Law and Policy sections, what fraction match the gold's acceptable list (article-level match). Law-side counts bracketed citations; policy-side counts both bracketed and prose references.

A third axis — substance correctness of the generated gap — is assessed by human evaluation on a 1-5 rubric and is not computed by this script.

## How to run

### Colab (recommended)

See `COLAB_INSTRUCTIONS.md`. The full 50-query pass plus metrics takes ~10–15 minutes on a free T4 GPU.

### Locally (if you have GPU or accept slow CPU runs)

```bash
.venv/bin/python evaluation/eval_run.py
```

The script auto-resumes from any cached `system-outputs.json` — useful if you've already done the slow generation phase on Colab and just want to re-run the metrics locally.

### Workflow split

- **Generation phase** (slow, requires LLM): produces `system-outputs.json`. Best run on Colab.
- **Metrics phase** (fast, deterministic, no LLM): reads `system-outputs.json`, writes `evaluation-results.md` and `system-outputs.md`. Runs in ~30 seconds locally on any machine.

## Runtime outputs (not committed)

The script produces these files inside `evaluation/`; they are gitignored:

- `system-outputs.json` — machine-readable cache of all 50 generated outputs and retrieval context. Used as the input for the metrics phase.
- `system-outputs.md` — human-readable record of the same.
- `evaluation-results.md` — the four metrics with per-query tables and aggregates.
- `eval_run.log` — runtime log.

Re-running `eval_run.py` regenerates all four.

## Dependencies

The repo's pinned `requirements.txt` covers everything the script needs (`transformers==4.46.3`, `sentence-transformers==3.3.1`, `torch==2.5.1`, `accelerate==1.1.1`, `spacy==3.8.2`, `diskcache==5.6.3`). No extra packages are required beyond `pip install -r requirements.txt`.

## Gold-set status labels

Each gold-set query has a status label that drives expected behaviour:

| Label | Meaning |
|---|---|
| `SILENT` | The policy genuinely does not address the obligation. |
| `PARTIAL` | The policy touches the obligation but coverage is incomplete. |
| `ADEQUATE` | The policy substantively covers the obligation. |
| `CONTRADICTORY` | The policy actively conflicts with the obligation. |
| Hyphenated variants (e.g., `ADEQUATE-PARTIAL`) | Borderline cases between two labels. |
| `MIXED` | Multi-facet query spanning multiple obligation types. |

See `evaluation-goldset.md` for the full per-query gold answers and acceptable chunk_ids.
