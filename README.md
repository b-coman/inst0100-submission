# Compliance Gap Analysis

A retrieval-augmented compliance gap-finding system for AI Act + GDPR
deployer obligations, evaluated against the Novara TalentLens policy
corpus. Single-call architecture: BGE-large bi-encoder retrieval +
single LLM inference call (Gemma 2-2B).

> **INST0100 — Generative AI for Information Processing.**
> Submission for the AI Compliance Gap Analysis project brief.

---

## Demo

The system is run via a Colab notebook (free T4 GPU):

- [`colab/run_simplified_colab.ipynb`](colab/run_simplified_colab.ipynb)

Open in Colab → Runtime → Change runtime type → **GPU (T4)** → Run all.
Section 4 of the notebook runs a single configurable query; Section 5
(optional) runs five demonstration queries and saves the outputs.

The local LLM (`google/gemma-2-2b-it`) is gated on HuggingFace. Accept
the licence on its model page, then add `HF_TOKEN` as a Colab secret
(left sidebar → key icon) before running.

---

## How it works

1. **Retrieval.** BGE-large bi-encoder embeds the user query, retrieves
   top-5 relevant law passages and top-5 relevant deployer-policy
   passages from a ~600-chunk legal corpus (EU AI Act, UK GDPR, Novara
   policy and supporting documents).
2. **Generation.** Single LLM call (Gemma 2-2B, greedy decoding).
   Prompt template merges the rules into the user turn (Gemma 2 chat
   templates do not support a system role).
3. **Grounding.** A footer reports the retrieval-pool confidence per
   side using mean / max / min cosine similarity plus a verbal label
   and pattern interpretation.

Output shape:

```
### What the law requires
[regulation/...] <obligation in verbatim legal phrasing>

### What the policy says
[deployer/...] <description of policy coverage, or explicit "policy
does not address ..." statement>

### Gap
[regulation/...] <gap finding>

---
Retrieval grounding (based on BGE cosine across top-5 chunks):
  Law passages:    strong   (mean=0.74, max=0.79, min=0.72)
  Policy passages: strong   (mean=0.73, max=0.76, min=0.71)
  Pattern: well-grounded on both sides.
```

---

## Evaluation

A separate 50-query deterministic evaluation suite lives in
[`evaluation/`](evaluation/), with two automated metrics (recall@5 and
citation accuracy) plus a human substance-correctness rubric. See
[`evaluation/README.md`](evaluation/README.md) and
[`evaluation/COLAB_INSTRUCTIONS.md`](evaluation/COLAB_INSTRUCTIONS.md)
to reproduce.

---

## Repository layout

```
src/
  simplified.py         single-call architecture
  ingestion.py          corpus loading and chunking
corpus/                 EU AI Act + UK GDPR + Novara policy + supporting docs
colab/                  Colab notebook for the demonstration
evaluation/             50-query gold set, eval script, Colab instructions
scripts/                corpus integrity + manifest utilities
```

---

## License

[MIT](LICENSE).
