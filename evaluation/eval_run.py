"""Deterministic evaluation of the simplified compliance gap analysis system.

Runs four metrics on the 50-query gold set (`.ido4shape/evaluation-goldset.md`):
  1. Recall@5            (retrieval — article-level prefix match)
  2. Top-1 hit rate      (retrieval — article-level prefix match)
  3. Citation accuracy   (generation — set comparison on [chunk_id] tokens)
  4. Quote faithfulness  (generation — token-LCS containment, threshold 0.85)

All four are deterministic — no LLM-as-judge anywhere.

Workflow:
  Phase 1 — Generate all 50 outputs with Gemma 2-2B, cache to disk after each.
  Phase 2 — Compute the four metrics from cached outputs.
  Phase 3 — Write two private documents under .ido4shape/.

Generation uses MPS+fp16 on Apple Silicon for tractable runtime. Greedy decoding
(`do_sample=False`, `repetition_penalty=1.05`, `max_new_tokens=550`) — identical
hyperparameters to the production simplified.py path. The device choice does
not affect substance under greedy decoding.

Usage:
  .venv/bin/python .ido4shape/eval_run.py
"""

from __future__ import annotations

import json
import logging
import os
import re
import sys
import time
import warnings
from pathlib import Path

# ───── Load .env so HF_TOKEN reaches transformers ─────
ENV_FILE = Path(__file__).resolve().parent.parent / ".env"
if ENV_FILE.exists():
    for line in ENV_FILE.read_text().splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, _, v = line.partition("=")
        os.environ.setdefault(k.strip(), v.strip())

# ───── Silence library chatter ─────
os.environ.setdefault("HF_HUB_DISABLE_PROGRESS_BARS", "1")
os.environ.setdefault("TOKENIZERS_PARALLELISM", "false")
logging.getLogger("transformers").setLevel(logging.ERROR)
logging.getLogger("sentence_transformers").setLevel(logging.ERROR)
logging.getLogger("huggingface_hub").setLevel(logging.ERROR)
warnings.filterwarnings("ignore")

# Make the project importable
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

# Paths and constants
HERE = Path(__file__).resolve().parent
GOLDSET_PATH = HERE / "evaluation-goldset.md"
OUTPUTS_JSON = HERE / "system-outputs.json"   # machine-readable, used by Phase 2
OUTPUTS_MD = HERE / "system-outputs.md"       # human-readable, the required private doc
RESULTS_MD = HERE / "evaluation-results.md"   # final results document

LLM_MODEL_ID = "google/gemma-2-2b-it"
MAX_NEW_TOKENS = 550
REPETITION_PENALTY = 1.05
FAITHFULNESS_THRESHOLD = 0.85


# ═════════════════════════════════════════════════════════════
# Gold-set parser
# ═════════════════════════════════════════════════════════════

def parse_goldset(path: Path) -> list[dict]:
    """Extract (n, query, status, law_ids, policy_ids) per gold entry."""
    text = path.read_text(encoding="utf-8")
    parts = re.split(r"^### Q(\d+) — ", text, flags=re.MULTILINE)[1:]
    out = []
    for i in range(0, len(parts), 2):
        n = int(parts[i])
        body = parts[i + 1]
        m_q = re.search(r'\*\*Query:\*\*\s*"([^"\n]+)"', body)
        m_s = re.search(r'\*\*Status:\*\*\s*([A-Z\-]+)', body)
        m_law = re.search(r'\*\*Acceptable law chunk_ids:\*\*\s*([^\n]+)', body)
        m_pol = re.search(r'\*\*Acceptable policy chunk_ids:\*\*\s*([^\n]+)', body)
        if not m_q or not m_s:
            continue
        out.append({
            "n": n,
            "query": m_q.group(1),
            "status": m_s.group(1),
            "law_ids": _parse_ids(m_law.group(1) if m_law else "none"),
            "policy_ids": _parse_ids(m_pol.group(1) if m_pol else "none"),
        })
    return out


def _parse_ids(s: str) -> list[str]:
    """Extract backtick-quoted chunk_ids; expand `#anchor` shorthand using the
    previous entry's base path."""
    if "none" in s.lower():
        return []
    raw = re.findall(r"`([^`]+)`", s)
    out = []
    last_base = None
    for r in raw:
        if r.startswith("#") and last_base is not None:
            out.append(f"{last_base}{r}")
        else:
            out.append(r)
            if "#" in r:
                last_base = r.split("#", 1)[0]
            else:
                last_base = r
    return out


# ═════════════════════════════════════════════════════════════
# Article-level chunk_id matching
# (gold and retriever may disagree on paragraph anchor; same article = match)
# ═════════════════════════════════════════════════════════════

def article_key(chunk_id: str) -> str:
    """Normalise to article-level key: strip `-para-N` suffix, drop `#whole`."""
    if "#" not in chunk_id:
        return chunk_id
    base, anchor = chunk_id.split("#", 1)
    anchor = anchor.rstrip("…").strip()
    if not anchor or anchor == "whole":
        return base
    anchor = re.sub(r"-para-\d+$", "", anchor)
    return f"{base}#{anchor}"


def to_article_key(citation: str) -> str:
    """Normalise either a chunk_id form ('regulation/...#article-27-para-1')
    OR a section_reference form ('EU AI Act Article 27 (para-1)') to the same
    canonical article-level key.

    Gemma cites in both forms (~76% section_reference, ~16% chunk_id in our
    50-query gold-set run); the gold set uses chunk_id form. Without this
    normalisation, citation matching would penalise the section_reference
    form despite it being semantically equivalent.
    """
    c = citation.strip().strip("*").strip()

    # Already chunk_id form
    if "/" in c and "#" in c:
        return article_key(c)
    if "/" in c:
        return c

    # Path-fragment forms (missing `regulation/` prefix)
    if c.startswith("uk-gdpr-art-") or c.startswith("eu-ai-act-"):
        return article_key(f"regulation/{c}")
    if c.startswith("novara-"):
        # Try deployer-extras first, fall back to deployer/
        return f"deployer-extras/{c.split('#')[0]}"

    cl = c.lower()

    # EU AI Act — Article N
    m = re.search(r"(?:eu\s+)?ai\s+act\s+(?:article|art\.?)\s*(\d+)", cl)
    if m:
        return f"regulation/eu-ai-act-2024-1689#article-{m.group(1)}"
    # EU AI Act — Annex N (roman)
    m = re.search(r"(?:eu\s+)?ai\s+act\s+annex\s+([ivx]+)", cl)
    if m:
        return f"regulation/eu-ai-act-2024-1689#annex-{m.group(1)}"
    # Plain "Article N" inside something that looks AI-Act-flavoured
    if "ai act" in cl:
        m = re.search(r"article\s*(\d+)", cl)
        if m:
            return f"regulation/eu-ai-act-2024-1689#article-{m.group(1)}"

    # UK / EU GDPR — Article N
    m = re.search(r"(?:uk\s+|eu\s+)?gdpr\s+(?:article|art\.?)\s*(\d+)", cl)
    if m:
        return f"regulation/uk-gdpr-art-{m.group(1)}"
    if "gdpr" in cl:
        m = re.search(r"article\s*(\d+)", cl)
        if m:
            return f"regulation/uk-gdpr-art-{m.group(1)}"

    # Novara AI Policy §N.M Title
    m = re.search(r"novara.*?§?\s*(\d+(?:\.\d+)+)", cl)
    if m:
        section = m.group(1).replace(".", "-")
        return f"deployer/novara-ai-policy-v3.1#section-{section}"
    # Novara TalentLens extras (DPIA, model card, transparency notice, etc.)
    for key, slug in [
        ("dpia", "deployer-extras/novara-talentlens-dpia"),
        ("model card", "deployer-extras/novara-talentlens-model-card"),
        ("transparency notice", "deployer-extras/novara-talentlens-transparency-notice"),
        ("intake assessment", "deployer-extras/novara-talentlens-model-intake-assessment"),
        ("governance report", "deployer-extras/novara-2025-ai-governance-report"),
    ]:
        if key in cl:
            return slug

    return c  # unrecognised


# ═════════════════════════════════════════════════════════════
# Phase 1 — generate outputs
# ═════════════════════════════════════════════════════════════

def setup_llm():
    """Load Gemma 2-2B. Prefer MPS+fp16; fall back to CPU+fp32."""
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer

    if torch.backends.mps.is_available():
        device, dtype = "mps", torch.float16
    elif torch.cuda.is_available():
        device, dtype = "cuda", torch.float16
    else:
        device, dtype = "cpu", torch.float32

    print(f"[gen] Loading Gemma 2-2B on {device}/{dtype}...")
    t0 = time.time()
    tok = AutoTokenizer.from_pretrained(LLM_MODEL_ID)
    # transformers 4.46.3 expects `torch_dtype=`; `dtype=` is forwarded to the
    # model __init__ in this version and errors.
    model = AutoModelForCausalLM.from_pretrained(LLM_MODEL_ID, torch_dtype=dtype).to(device)
    print(f"[gen] Loaded in {time.time()-t0:.1f}s")
    return tok, model, device


def call_llm(tok, model, user_msg: str) -> str:
    """One greedy generate call. Same hyperparameters as simplified.py."""
    import torch
    messages = [{"role": "user", "content": user_msg}]
    formatted = tok.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
    inputs = tok(formatted, return_tensors="pt").to(model.device)
    with torch.no_grad():
        outputs = model.generate(
            **inputs,
            max_new_tokens=MAX_NEW_TOKENS,
            do_sample=False,
            repetition_penalty=REPETITION_PENALTY,
            pad_token_id=tok.eos_token_id,
        )
    gen_ids = outputs[0][inputs["input_ids"].shape[1]:]
    return tok.decode(gen_ids, skip_special_tokens=True)


def generate_all(gold: list[dict]) -> dict:
    """Generate outputs for all queries; cache to disk after each (resumable)."""
    from src import simplified

    cache = {}
    if OUTPUTS_JSON.exists():
        cache = json.loads(OUTPUTS_JSON.read_text())
        print(f"[gen] Resuming with {len(cache)} cached outputs")

    todo = [e for e in gold if str(e["n"]) not in cache]
    if not todo:
        print("[gen] All outputs cached; skipping generation")
        return cache

    retriever = simplified._ensure_retriever()
    tok, model, device = setup_llm()

    for entry in todo:
        key = str(entry["n"])
        q = entry["query"]
        print(f"[gen] Q{entry['n']}: {q[:70]}...")
        t0 = time.time()

        reg_hits = retriever.retrieve(q, top_k=5, corpus_filter="REG")
        dep_hits = retriever.retrieve(q, top_k=5, corpus_filter=("DEP", "DEP_EXTRAS"))

        user_msg = simplified.USER_MESSAGE_TEMPLATE.format(
            query=q,
            reg_text=simplified._format_chunks(reg_hits),
            dep_text=simplified._format_chunks(dep_hits),
        )
        answer = call_llm(tok, model, user_msg)

        cache[key] = {
            "n": entry["n"],
            "query": q,
            "status": entry["status"],
            "answer": answer,
            "retrieved_law": [(c.chunk_id, float(s)) for c, s in reg_hits],
            "retrieved_policy": [(c.chunk_id, float(s)) for c, s in dep_hits],
            "retrieved_law_texts": {c.chunk_id: c.chunk_text for c, _ in reg_hits},
            "retrieved_policy_texts": {c.chunk_id: c.chunk_text for c, _ in dep_hits},
            "device": device,
        }
        OUTPUTS_JSON.write_text(json.dumps(cache, indent=2))
        print(f"[gen]   {time.time()-t0:.1f}s")

    return cache


# ═════════════════════════════════════════════════════════════
# Eval 1 — Recall@5  (deterministic, set comparison)
# ═════════════════════════════════════════════════════════════

def recall_at_5(accepted: list[str], retrieved: list[str]):
    if not accepted:
        return None
    acc = {article_key(a) for a in accepted}
    ret = {article_key(r) for r in retrieved}
    return len(acc & ret) / len(acc)


# ═════════════════════════════════════════════════════════════
# Eval 2 — Top-1 Hit Rate  (deterministic, set membership)
# ═════════════════════════════════════════════════════════════

def top1_hit(accepted: list[str], retrieved: list[str]):
    if not accepted or not retrieved:
        return None
    acc = {article_key(a) for a in accepted}
    return article_key(retrieved[0]) in acc


# ═════════════════════════════════════════════════════════════
# Eval 3 — Citation Accuracy  (deterministic, regex + set comparison)
# ═════════════════════════════════════════════════════════════

CITATION_RE = re.compile(r"\[([^\]]+)\]")


def split_sections(answer: str) -> dict[str, str]:
    out = {"law": "", "policy": "", "gap": ""}
    current = None
    for line in answer.splitlines():
        l = line.strip().lower()
        if l.startswith("### what the law"):
            current = "law"; continue
        if l.startswith("### what the policy"):
            current = "policy"; continue
        if l.startswith("### gap"):
            current = "gap"; continue
        if current is not None:
            out[current] += line + "\n"
    return out


def extract_citations(text: str) -> list[str]:
    return CITATION_RE.findall(text)


# Prose-citation extractor (A1).  Gemma rarely uses [brackets] in the Policy
# section; instead it writes prose like "The Novara AI Policy v3.1 §4.4 …".
# This helper finds those implicit references so policy citation accuracy is
# measurable. Each returned string is shaped so `to_article_key` can resolve
# it to a chunk_id.
_POLICY_SECTION_RE = re.compile(r"§\s*(\d+(?:\.\d+)+)")
_POLICY_SECTION_WORD_RE = re.compile(r"\bSection\s+(\d+(?:\.\d+)+)\b", re.IGNORECASE)
_EXTRAS_PATTERNS = [
    (re.compile(r"\bDPIA\b", re.IGNORECASE), "Novara TalentLens DPIA"),
    (re.compile(r"\bModel Card\b", re.IGNORECASE), "Novara TalentLens Model Card"),
    (re.compile(r"\bTransparency Notice\b", re.IGNORECASE), "Novara TalentLens Transparency Notice"),
    (re.compile(r"\bIntake Assessment\b", re.IGNORECASE), "Novara TalentLens Intake Assessment"),
    (re.compile(r"\bGovernance Report\b", re.IGNORECASE), "Novara TalentLens Governance Report"),
]


def extract_prose_citations(text: str) -> list[str]:
    """Pull implicit policy references out of prose (no [brackets] required).
    Returns canonical citation strings that `to_article_key` resolves to chunk_ids.
    """
    refs: list[str] = []
    seen: set[str] = set()

    def _add(s: str) -> None:
        key = s.lower()
        if key not in seen:
            refs.append(s)
            seen.add(key)

    for m in _POLICY_SECTION_RE.finditer(text):
        _add(f"Novara AI Policy §{m.group(1)}")
    for m in _POLICY_SECTION_WORD_RE.finditer(text):
        _add(f"Novara AI Policy §{m.group(1)}")
    for pat, canonical in _EXTRAS_PATTERNS:
        if pat.search(text):
            _add(canonical)
    return refs


def citation_accuracy_section(citations: list[str], accepted: list[str]):
    if not citations or not accepted:
        return None
    acc = {to_article_key(a) for a in accepted}
    hits = sum(1 for c in citations if to_article_key(c) in acc)
    return hits / len(citations)


# ═════════════════════════════════════════════════════════════
# Eval 4 — Quote Faithfulness  (deterministic, token-LCS containment)
# ═════════════════════════════════════════════════════════════

WORD_RE = re.compile(r"\w+")


def tokenize(text: str) -> list[str]:
    return [t.lower() for t in WORD_RE.findall(text)]


def longest_contig_run(quote_tok: list[str], doc_tok: list[str]) -> int:
    """Length of longest contiguous run of quote_tok appearing in doc_tok."""
    if not quote_tok or not doc_tok:
        return 0
    pos: dict[str, list[int]] = {}
    for i, t in enumerate(doc_tok):
        pos.setdefault(t, []).append(i)
    best = 0
    for s in range(len(quote_tok)):
        for ds in pos.get(quote_tok[s], ()):
            length = 0
            while (s + length < len(quote_tok)
                   and ds + length < len(doc_tok)
                   and quote_tok[s + length] == doc_tok[ds + length]):
                length += 1
            if length > best:
                best = length
    return best


def faithfulness_ratio(quote_tok: list[str], doc_tok: list[str]) -> float:
    if not quote_tok:
        return 0.0
    return longest_contig_run(quote_tok, doc_tok) / len(quote_tok)


# Extract (cited_id, claimed_content) pairs from the system answer.
# Pattern: [chunk_id] followed by text until the next [chunk_id], next ###, or end.
PAIR_RE = re.compile(r"\[([^\]]+)\]\s*(.+?)(?=\[[^\]]+\]|\n###|\n---|\Z)", re.DOTALL)


def extract_pairs(answer: str) -> list[dict]:
    out = []
    # Tag each pair with which ### section it falls in
    sections = []
    matches = list(re.finditer(r"^###\s+(.+?)$", answer, flags=re.MULTILINE))
    boundaries = [(0, "preamble")] + [(m.start(), m.group(1)) for m in matches] + [(len(answer), None)]
    for i in range(len(boundaries) - 1):
        start, name = boundaries[i]
        end, _ = boundaries[i + 1]
        sections.append((name, answer[start:end]))
    for name, text in sections:
        nl = (name or "").lower()
        sec = "law" if "law" in nl else ("policy" if "policy" in nl else ("gap" if "gap" in nl else "other"))
        for cid, content in PAIR_RE.findall(text):
            content = content.strip()
            if len(content) > 5:
                out.append({"section": sec, "cited_id": cid, "content": content})
    return out


def faithfulness_for_query(o: dict, threshold: float = FAITHFULNESS_THRESHOLD) -> dict:
    all_chunks = {**o["retrieved_law_texts"], **o["retrieved_policy_texts"]}
    chunk_toks = {cid: tokenize(text) for cid, text in all_chunks.items()}

    pairs = extract_pairs(o["answer"])
    # B2: restrict faithfulness to the Law section. The prompt's
    # verbatim-quoting rule applies there; Gap-section citations are pointers,
    # not quotes, and Policy-section content is prose attribution rather than
    # quotation. Including them inflates the hallucination count without
    # measuring anything the prompt asked for.
    pairs = [p for p in pairs if p["section"] == "law"]
    classified = []
    for p in pairs:
        qt = tokenize(p["content"])
        if len(qt) < 5:
            continue
        cited = p["cited_id"]
        # Lookup: try exact id, then article-level (handles both chunk_id and
        # section_reference citation forms via to_article_key).
        cited_toks = chunk_toks.get(cited)
        if cited_toks is None:
            ak = to_article_key(cited)
            for real_id, real_toks in chunk_toks.items():
                if to_article_key(real_id) == ak:
                    cited_toks = real_toks
                    break
        if cited_toks is None:
            classified.append({**p, "verdict": "hallucinated_citation"})
            continue
        ratio = faithfulness_ratio(qt, cited_toks)
        if ratio >= threshold:
            classified.append({**p, "verdict": "bound", "ratio": round(ratio, 2)})
            continue
        # Try other retrieved chunks (different article)
        best_r, best_id = 0.0, None
        cited_ak = to_article_key(cited)
        for other_id, other_toks in chunk_toks.items():
            if to_article_key(other_id) == cited_ak:
                continue
            r = faithfulness_ratio(qt, other_toks)
            if r > best_r:
                best_r, best_id = r, other_id
        if best_r >= threshold:
            classified.append({**p, "verdict": "misbound", "actually_from": best_id, "ratio": round(best_r, 2)})
        else:
            classified.append({**p, "verdict": "hallucinated",
                               "cited_ratio": round(ratio, 2), "other_ratio": round(best_r, 2)})

    bound = sum(1 for c in classified if c["verdict"] == "bound")
    mis = sum(1 for c in classified if c["verdict"] == "misbound")
    hall = sum(1 for c in classified if c["verdict"].startswith("hallucinated"))
    total = bound + mis + hall
    return {
        "total": total,
        "bound": bound,
        "misbound": mis,
        "hallucinated": hall,
        "binding_rate": (bound / total) if total else None,
        "details": classified,
    }


# ═════════════════════════════════════════════════════════════
# Document writers
# ═════════════════════════════════════════════════════════════

def write_outputs_md(outputs: dict):
    """Human-readable record of all 50 system outputs + retrieval context."""
    L = [
        "# System Outputs — 50 Gold-Set Queries",
        "",
        "> Private document. Stored under `.ido4shape/` (gitignored).",
        "> Generated by `.ido4shape/eval_run.py`.",
        "> System: Gemma 2-2B (greedy, `repetition_penalty=1.05`, `max_new_tokens=550`).",
        "> Retriever: BGE-large-en-v1.5, top-5 per side (REG and DEP/DEP_EXTRAS).",
        "",
    ]
    for n in sorted([int(k) for k in outputs.keys()]):
        o = outputs[str(n)]
        L += [
            f"## Q{n} — {o['status']}",
            "",
            f"**Query:** {o['query']}",
            "",
            "**Retrieved law (top-5):**",
        ]
        for cid, sc in o["retrieved_law"]:
            L.append(f"- `{cid}` ({sc:.3f})")
        L += ["", "**Retrieved policy (top-5):**"]
        for cid, sc in o["retrieved_policy"]:
            L.append(f"- `{cid}` ({sc:.3f})")
        L += ["", "**System answer:**", "", "```", o["answer"].strip(), "```", ""]
    OUTPUTS_MD.write_text("\n".join(L))


def _fmt(x):
    return f"{x:.2f}" if isinstance(x, float) else ("—" if x is None else str(x))


def write_results_md(recall_data, top1_data, citation_data, quote_data):
    n = len(recall_data)
    L = [
        "# Evaluation Results",
        "",
        "> Private document. Stored under `.ido4shape/` (gitignored).",
        f"> Four deterministic metrics on {n} queries from the gold set.",
        "> **No LLM-as-judge in any metric.**",
        "> System: Gemma 2-2B + BGE-large, greedy decoding.",
        "",
        "---",
        "",
    ]

    # ─────────── 1. Recall@5 ───────────
    L += [
        "## 1. Recall@5",
        "",
        "**What it measures.** Of the chunk_ids the gold set marks as acceptable for a "
        "query, what fraction appear in BGE's top-5 retrieved chunks. Computed per side "
        "(law and policy) at article-level granularity, so `#article-27-para-1` and "
        "`#article-27-para-2` count as the same article.",
        "",
        "**Per-query table:**",
        "",
        "| Q | Status | Law recall@5 | Policy recall@5 |",
        "|---|---|---|---|",
    ]
    for r in recall_data:
        L.append(f"| Q{r['n']} | {r['status']} | {_fmt(r['law_recall_at_5'])} | {_fmt(r['policy_recall_at_5'])} |")
    lv = [r["law_recall_at_5"] for r in recall_data if r["law_recall_at_5"] is not None]
    pv = [r["policy_recall_at_5"] for r in recall_data if r["policy_recall_at_5"] is not None]
    L += [
        "",
        "**Aggregates:**",
        f"- Mean law recall@5: {sum(lv)/len(lv):.3f} (n={len(lv)})" if lv else "- Mean law recall@5: n/a",
        f"- Mean policy recall@5: {sum(pv)/len(pv):.3f} (n={len(pv)})" if pv else "- Mean policy recall@5: n/a",
        f"- Queries with law recall@5 = 1.0: {sum(1 for v in lv if v == 1.0)}/{len(lv)}",
        f"- Queries with policy recall@5 = 1.0: {sum(1 for v in pv if v == 1.0)}/{len(pv)}",
        "",
        "**What this number means.** Higher is better; 1.0 means every acceptable chunk "
        "for that side reached the LLM. A low recall@5 implies the LLM never had a "
        "chance to cite the right chunk — failure is in retrieval, not generation.",
        "",
        "---",
        "",
    ]

    # ─────────── 2. Top-1 Hit Rate ───────────
    L += [
        "## 2. Top-1 Hit Rate",
        "",
        "**What it measures.** Whether BGE's rank-1 retrieved chunk is in the acceptable "
        "list for that query, per side. Article-level match.",
        "",
        "**Per-query table:**",
        "",
        "| Q | Status | Law top-1 | Policy top-1 |",
        "|---|---|---|---|",
    ]
    for r in top1_data:
        l = "✓" if r["law_top1"] is True else ("✗" if r["law_top1"] is False else "—")
        p = "✓" if r["policy_top1"] is True else ("✗" if r["policy_top1"] is False else "—")
        L.append(f"| Q{r['n']} | {r['status']} | {l} | {p} |")
    lh = [r["law_top1"] for r in top1_data if r["law_top1"] is not None]
    ph = [r["policy_top1"] for r in top1_data if r["policy_top1"] is not None]
    L += [
        "",
        "**Aggregates:**",
        f"- Law top-1 hit rate: {sum(lh)/len(lh):.3f} ({sum(lh)}/{len(lh)})" if lh else "- Law top-1: n/a",
        f"- Policy top-1 hit rate: {sum(ph)/len(ph):.3f} ({sum(ph)}/{len(ph)})" if ph else "- Policy top-1: n/a",
        "",
        "**What this number means.** Higher is better. Combined with recall@5: high "
        "recall@5 with low top-1 indicates the right chunk is present but dominated by "
        "noise — a candidate for reranking. Low recall@5 indicates a deeper retrieval "
        "miss that reranking cannot fix.",
        "",
        "---",
        "",
    ]

    # ─────────── 3. Citation Accuracy ───────────
    L += [
        "## 3. Citation Accuracy",
        "",
        "**What it measures.** Of the citations the system emits in its Law and Policy "
        "sections, what fraction are acceptable chunk_ids from the gold (article-level "
        "match). Law-side counts `[bracketed]` citations only (Gemma reliably uses "
        "brackets there). Policy-side counts both `[bracketed]` *and* prose references "
        "(e.g., \"the Novara AI Policy v3.1 §4.4\", \"the DPIA\") since Gemma rarely "
        "brackets policy citations — a prose-citation extractor finds them.",
        "",
        "**Per-query table:**",
        "",
        "| Q | Status | Law cite acc | Policy cite acc | #law cites | #policy cites |",
        "|---|---|---|---|---|---|",
    ]
    for r in citation_data:
        L.append(
            f"| Q{r['n']} | {r['status']} | {_fmt(r['law_citation_accuracy'])} | "
            f"{_fmt(r['policy_citation_accuracy'])} | {len(r['law_citations'])} | "
            f"{len(r['policy_citations'])} |"
        )
    lac = [r["law_citation_accuracy"] for r in citation_data if r["law_citation_accuracy"] is not None]
    pac = [r["policy_citation_accuracy"] for r in citation_data if r["policy_citation_accuracy"] is not None]
    L += [
        "",
        "**Aggregates:**",
        f"- Mean law citation accuracy: {sum(lac)/len(lac):.3f} (n={len(lac)})" if lac else "- Mean law citation accuracy: n/a",
        f"- Mean policy citation accuracy: {sum(pac)/len(pac):.3f} (n={len(pac)})" if pac else "- Mean policy citation accuracy: n/a",
        "",
        "**What this number means.** Higher is better. This tests whether the LLM "
        "*selected* a relevant chunk to cite from the retrieved set. Combined with "
        "recall@5: low citation accuracy with high recall@5 means the LLM had the right "
        "chunk but picked a wrong one — a generation/selection failure.",
        "",
        "---",
        "",
    ]

    # ─────────── 4. Quote Faithfulness ───────────
    L += [
        "## 4. Quote Faithfulness",
        "",
        "**What it measures.** For each `[chunk_id] claimed-content` pair in the "
        "**Law section only**, whether the claimed content is contiguously present in "
        "the cited chunk's text. Threshold: ≥0.85 longest-contiguous-token-run / quote "
        f"length (value: {FAITHFULNESS_THRESHOLD}). "
        "Why Law section only: the prompt's verbatim-quoting rule applies to Law-side "
        "content; Gap-section citations are pointers (not quotes) and Policy-section "
        "content is prose attribution. Including them inflates the hallucination count "
        "without measuring anything the prompt asks for.",
        "",
        "**Verdict classes:**",
        "- **Bound** — content ≥0.85 contiguous match with the cited chunk.",
        "- **Mis-bound** — content <0.85 with cited, but ≥0.85 with some *other* retrieved chunk (LLM cited the wrong chunk for content it actually had).",
        "- **Hallucinated** — content <0.85 with all retrieved chunks.",
        "",
        "**Per-query table:**",
        "",
        "| Q | Status | #pairs | Bound | Mis-bound | Hallucinated | Binding rate |",
        "|---|---|---|---|---|---|---|",
    ]
    for r in quote_data:
        L.append(
            f"| Q{r['n']} | {r['status']} | {r['total']} | {r['bound']} | "
            f"{r['misbound']} | {r['hallucinated']} | {_fmt(r['binding_rate'])} |"
        )
    tp = sum(r["total"] for r in quote_data)
    tb = sum(r["bound"] for r in quote_data)
    tm = sum(r["misbound"] for r in quote_data)
    th = sum(r["hallucinated"] for r in quote_data)
    L += [
        "",
        "**Aggregates:**",
        f"- Total (citation, content) pairs analysed: {tp}",
    ]
    if tp:
        L += [
            f"- Bound: {tb} ({100*tb/tp:.1f}%)",
            f"- Mis-bound: {tm} ({100*tm/tp:.1f}%)",
            f"- Hallucinated: {th} ({100*th/tp:.1f}%)",
        ]
    L += [
        "",
        "**What this number means.** Higher binding rate is better. Mis-bound and "
        "hallucinated rates above ~5% indicate the LLM is not staying grounded in the "
        "specific chunk it cites — the citation/text-binding failure mode the "
        "evaluation findings doc flagged as the dominant generation-side risk.",
        "",
    ]

    RESULTS_MD.write_text("\n".join(L))


# ═════════════════════════════════════════════════════════════
# Main
# ═════════════════════════════════════════════════════════════

def main():
    gold = parse_goldset(GOLDSET_PATH)
    print(f"[main] Parsed {len(gold)} gold entries")

    # Phase 1
    print("[main] Phase 1: generate outputs")
    outputs = generate_all(gold)
    write_outputs_md(outputs)
    print(f"[main] Outputs written to {OUTPUTS_MD}")

    # Phase 2: per-query metric rows
    print("[main] Phase 2: compute metrics")
    recall_data, top1_data, citation_data, quote_data = [], [], [], []
    for entry in gold:
        key = str(entry["n"])
        if key not in outputs:
            continue
        o = outputs[key]
        ret_law = [cid for cid, _ in o["retrieved_law"]]
        ret_pol = [cid for cid, _ in o["retrieved_policy"]]

        recall_data.append({
            "n": entry["n"], "status": entry["status"],
            "law_recall_at_5": recall_at_5(entry["law_ids"], ret_law),
            "policy_recall_at_5": recall_at_5(entry["policy_ids"], ret_pol),
        })
        top1_data.append({
            "n": entry["n"], "status": entry["status"],
            "law_top1": top1_hit(entry["law_ids"], ret_law),
            "policy_top1": top1_hit(entry["policy_ids"], ret_pol),
        })
        sec = split_sections(o["answer"])
        law_cites = extract_citations(sec["law"])
        # A1: policy citations include both bracketed AND prose forms, since
        # Gemma overwhelmingly uses prose ("Novara AI Policy v3.1 §4.4 …")
        # rather than [brackets] in the policy section.
        pol_cites = extract_citations(sec["policy"]) + extract_prose_citations(sec["policy"])
        citation_data.append({
            "n": entry["n"], "status": entry["status"],
            "law_citations": law_cites,
            "policy_citations": pol_cites,
            "law_citation_accuracy": citation_accuracy_section(law_cites, entry["law_ids"]),
            "policy_citation_accuracy": citation_accuracy_section(pol_cites, entry["policy_ids"]),
        })
        qf = faithfulness_for_query(o)
        quote_data.append({"n": entry["n"], "status": entry["status"], **qf})

    # Phase 3
    write_results_md(recall_data, top1_data, citation_data, quote_data)
    print(f"[main] Results written to {RESULTS_MD}")


if __name__ == "__main__":
    main()
