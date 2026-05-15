# Colab Generation — Instructions

Run the 50-query generation on Colab GPU, then optionally compute the four
deterministic metrics in the same Colab session, or locally afterwards.

**Why Colab.** Gemma 2-2B + BGE-large together peak around ~7 GB RAM; this is
tight on an 8 GB consumer Mac. Colab's free T4 GPU (16 GB VRAM) runs the whole
50-query pass in ~10–15 minutes.

---

## Prerequisites

- A Google account with Colab access (free tier is fine — T4 GPU).
- A HuggingFace token with access to `google/gemma-2-2b-it`. The model is gated
  — visit https://huggingface.co/google/gemma-2-2b-it on a browser, click
  **Agree and access repository**, then create a read token at
  https://huggingface.co/settings/tokens.

---

## Step 1 — Open a new Colab notebook with GPU runtime

1. Go to https://colab.research.google.com/ → **New notebook**.
2. **Runtime → Change runtime type → Hardware accelerator: T4 GPU → Save.**

---

## Step 2 — Clone the repo and install dependencies

```python
!git clone https://github.com/dariacoman/inst0100-compliance-gap-analysis.git
%cd inst0100-compliance-gap-analysis
!pip install -q transformers==4.46.3 sentence-transformers==3.3.1 torch==2.5.1 accelerate==1.1.1 spacy==3.8.2 diskcache==5.6.3
!python -m spacy download en_core_web_sm 2>/dev/null || true
!mkdir -p embeddings_bge
```

The `evaluation/` folder is in the repo — no separate upload needed for
`eval_run.py` or the gold set.

---

## Step 3 — Fix the torchvision compatibility issue

The pinned `torch==2.5.1` leaves Colab's pre-installed `torchvision` on an
incompatible version, which breaks the transformers import path. Remove
torchvision (not needed for LLM inference) and restart the runtime.

```python
!pip uninstall -y torchvision torchaudio
```

Then: **Runtime → Restart session** in the Colab menu. After restart, **re-run
Step 2's first three cells** (`%cd`, the `pip install` is not strictly
needed again since packages persist, but the `%cd` is).

---

## Step 4 — Set HuggingFace token

Replace the placeholder with your token:

```python
import os
HF_TOKEN = "hf_REPLACE_WITH_YOUR_TOKEN"
os.environ["HF_TOKEN"] = HF_TOKEN
os.environ["HUGGING_FACE_HUB_TOKEN"] = HF_TOKEN
with open(".env", "w") as f:
    f.write(f"HF_TOKEN={HF_TOKEN}\nHUGGING_FACE_HUB_TOKEN={HF_TOKEN}\n")
print("Token set.")
```

If you store the token in Colab Secrets, use this instead:

```python
from google.colab import userdata
import os
HF_TOKEN = userdata.get('HF_TOKEN')
os.environ["HF_TOKEN"] = HF_TOKEN
os.environ["HUGGING_FACE_HUB_TOKEN"] = HF_TOKEN
with open(".env", "w") as f:
    f.write(f"HF_TOKEN={HF_TOKEN}\nHUGGING_FACE_HUB_TOKEN={HF_TOKEN}\n")
print("Token loaded from Colab Secrets.")
```

---

## Step 5 — Run the evaluation

```python
!python evaluation/eval_run.py
```

This runs the full pipeline:

- Embeds the corpus with BGE-large (~30 seconds on T4)
- Downloads Gemma 2-2B if not cached (~5 GB, one-time, 2–5 minutes)
- Generates outputs for all 50 queries (~5–10 minutes)
- Saves progress to `evaluation/system-outputs.json` after each query (resumable)
- Computes the four metrics
- Writes `evaluation/system-outputs.md` and `evaluation/evaluation-results.md`

**Expected runtime:** ~10–15 minutes on T4. If anything fails partway through,
just re-run this cell — the script resumes from `system-outputs.json`.

---

## Step 6 — Download the outputs

```python
from google.colab import files
files.download("evaluation/evaluation-results.md")
files.download("evaluation/system-outputs.md")
files.download("evaluation/system-outputs.json")
```

The first two are human-readable Markdown; the third is the machine-readable
cache (~1 MB) which you can use to re-run the metrics locally without
regenerating.

---

## Running the metrics locally from a downloaded cache

If you have `system-outputs.json` from a Colab run, place it at
`evaluation/system-outputs.json` and run:

```bash
.venv/bin/python evaluation/eval_run.py
```

The script detects the cached outputs, skips generation entirely (no LLM
needed), computes the four metrics, and writes the results documents in ~30
seconds with ~200 MB RAM.

---

## Troubleshooting

- **"You need to accept the conditions for google/gemma-2-2b-it"** — go to
  https://huggingface.co/google/gemma-2-2b-it on a browser, click **Agree and
  access repository**. Your token doesn't grant access until you accept the
  gated-model terms.
- **`operator torchvision::nms does not exist`** — torchvision version
  mismatch. Run Step 3 and restart the runtime.
- **CUDA out of memory** — restart the runtime (Runtime → Restart). T4 has
  plenty of room for Gemma 2-2B; this only happens if something else is loaded.
- **Generation hangs on a specific query** — let it run; some queries produce
  longer outputs than others. Each query is capped at 550 new tokens, so
  worst-case latency is ~20 seconds per query on T4.
- **Cached corpus embeddings.** If you've already run `embeddings_bge/embeddings.npy`
  on a previous Colab session and want to skip the 30-second re-embed, upload
  that file via `from google.colab import files; files.upload()` and move it
  to `embeddings_bge/`.
