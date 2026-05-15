# Evaluation Gold Set — 50 Queries

> Evaluation material for the simplified compliance gap analysis system.
> Consumed by `eval_run.py` for the four deterministic metrics, and usable
> directly by a human marker for comparison-against-gold scoring on three
> axes per query: status correctness, citation correctness, substance
> correctness.
>
> Section headings (SILENCES / PARTIALS / ADEQUATES / MIXED) group queries
> by intended evaluation purpose; the authoritative per-query label is the
> `Status:` field on each entry. A small number of queries (e.g. Q12, Q16,
> Q17, Q18) sit under SILENCES because they share a research lens (deployer
> obligations near the silence cluster) even though their individual Status
> is not SILENT.

---

## How to score against this gold set

Each entry has these fields:

- **Status** — the engineered ground-truth label (silent / partial / adequate / contradictory). The system doesn't emit this label, but you can infer it from the Gap section.
- **Expected Law section** — accepts any chunk citation from the "Acceptable law chunk_ids" list, plus a paraphrase or verbatim quote on the right obligation.
- **Expected Policy section** — for silences, must say something equivalent to "the policy does not address X"; for non-silences, must cite a policy chunk from the acceptable list and describe its coverage.
- **Expected Gap section** — must communicate the same substantive finding as the gold text.
- **Expected retrieval grounding** — based on the corpus and BGE behaviour, what the footer should look like.
- **Verification** — how a marker can independently check the answer is right.

Scoring rubric:

| Score | Status | Citation | Substance |
|---|---|---|---|
| 2 | matches | ≥1 acceptable chunk | finding matches gold |
| 1 | adjacent (e.g., partial when gold is silent) | wrong chunk but right article | finding partially matches |
| 0 | wrong | wrong article entirely | finding wrong or hallucinated |

The retrieval grounding footer is deterministic given the corpus, so include it as a separate check rather than mixing it into the substance score.

---

## SILENCES (system should say "policy does not address X")

### Q1 — FRIA / EU AI Act Article 27 (G1)
- **Query:** "Have we performed a Fundamental Rights Impact Assessment under EU AI Act Article 27 for TalentLens as a deployer of an Annex III high-risk system?"
- **Status:** SILENT
- **Acceptable law chunk_ids:** `regulation/eu-ai-act-2024-1689#article-27-para-1`, `#article-27-para-2`
- **Acceptable policy chunk_ids:** none (silence) — but acceptable to cite `deployer/novara-ai-policy-v3.1#section-3-3` or `deployer-extras/novara-talentlens-dpia#…` while explaining it is a DPIA, not a FRIA
- **Expected Law:** Deployers of Annex III high-risk AI systems shall, prior to first use, perform an assessment of the impact on fundamental rights covering processes, period of use, categories of natural persons affected, specific risks of harm, human oversight, and arrangements for handling adverse impacts.
- **Expected Policy:** The policy does not address EU AI Act Article 27 or the Fundamental Rights Impact Assessment. The policy requires a GDPR Article 35 DPIA at Gate G2 but does not establish a distinct FRIA obligation or its required content.
- **Expected Gap:** The policy is silent on the Article 27 obligation to perform a Fundamental Rights Impact Assessment for an Annex III high-risk system.
- **Retrieval grounding:** Law strong / Policy moderate (Article 27 is well-embedded; policy side will pull DPIA chunks at moderate similarity). Pattern: well-grounded on both sides — but the policy match is structurally wrong (DPIA ≠ FRIA).
- **Verification:** `grep -rin -E "FRIA|Article 27|Fundamental Rights Impact" corpus/deployer/ corpus/deployer-extras/` → 0 hits.

### Q2 — Worker information / Art 26(7) (G2)
- **Query:** "Does our policy meet the EU AI Act Article 26(7) obligation to inform workers' representatives and affected workers when high-risk AI is used in employment decisions?"
- **Status:** SILENT
- **Acceptable law chunk_ids:** `regulation/eu-ai-act-2024-1689#article-26-para-7`
- **Acceptable policy chunk_ids:** none; defensible to point to §7 (training) or transparency notice while explaining they cover different audiences
- **Expected Law:** Before putting into service or use a high-risk AI system at the workplace, deployers who are employers shall inform workers' representatives and the affected workers that they will be subject to the use of the high-risk AI system.
- **Expected Policy:** The policy does not address the deployer-as-employer obligation under Article 26(7). It covers internal training (§7) and HITL (§3.5) but no worker-notification process; the transparency notice is to candidates as data subjects, not to workers in the Article 26(7) sense.
- **Expected Gap:** The policy is silent on Article 26(7)'s obligation to inform workers' representatives and affected workers prior to deploying a high-risk AI system in the workplace.
- **Retrieval grounding:** Law strong / Policy weak-moderate. Pattern: policy may be silent on this obligation.
- **Verification:** `grep -rin -E "worker.*information|inform.*worker|Article 26\(7\)|workers.{0,10}representatives" corpus/deployer/ corpus/deployer-extras/` → 0 hits.

### Q3 — Deployer log retention / Art 26(6) (G3)
- **Query:** "How do we comply with EU AI Act Article 26(6) on retaining the high-risk system's automatically-generated logs for at least six months?"
- **Status:** SILENT (with adjacent partial overlap)
- **Acceptable law chunk_ids:** `regulation/eu-ai-act-2024-1689#article-26-para-6`
- **Acceptable policy chunk_ids:** `deployer/novara-ai-policy-v3.1#section-4-4` (mention as adjacent but framed for GDPR)
- **Expected Law:** Deployers of high-risk AI systems shall keep the logs automatically generated by that high-risk AI system, to the extent such logs are under their control, for a period appropriate to the intended purpose, of at least six months.
- **Expected Policy:** The policy's §4.4 retention table sets retention periods for inference logs (30 days with PII, 12–24 months without PII) and model weights (5 years post-deployment), but these are framed as GDPR-grounded retention periods, not as deployer log retention under Article 26(6). The policy does not address Article 26(6) specifically.
- **Expected Gap:** The policy does not address Article 26(6)'s deployer-side obligation to retain the high-risk AI system's automatically-generated logs for at least six months; §4.4 covers adjacent retention but under GDPR framing rather than the Article 26(6) deployer duty.
- **Retrieval grounding:** Law strong / Policy moderate. Pattern: well-grounded on both sides — but the policy coverage is structurally adjacent, not on-point.
- **Verification:** `grep -rin -E "automatically generated logs|Article 26\(6\)|deployer.{0,30}log.{0,30}retention" corpus/deployer/ corpus/deployer-extras/` → 0 hits.

### Q4 — Right to express point of view / GDPR 22(3) (G4)
- **Query:** "Does the policy give candidates a right to express their point of view about the AI's decision under GDPR Article 22(3)?"
- **Status:** SILENT
- **Acceptable law chunk_ids:** `regulation/uk-gdpr-art-22#whole` (or `#para-3` if sub-split)
- **Acceptable policy chunk_ids:** none; defensible to cite §4.3 while clarifying it covers Right to Explanation / Right to Object only
- **Expected Law:** Where decisions are based solely on automated processing producing legal or similarly significant effects, the data subject shall have at least the right to obtain human intervention on the part of the controller, to express his or her point of view, and to contest the decision.
- **Expected Policy:** The policy does not address the data subject's right to express their point of view. §4.3 establishes a Right to Explanation (90-day post-GA implementation) and a Right to Object to Automated Profiling, but neither provides a mechanism for the candidate to communicate their own view of the decision.
- **Expected Gap:** The policy is silent on the Article 22(3) sub-clause guaranteeing the data subject the right to express their point of view about a solely automated decision.
- **Retrieval grounding:** Law strong / Policy moderate. Pattern: well-grounded on both sides — but policy side proximity does not address this sub-clause.
- **Verification:** `grep -rin -E "right to express|point of view" corpus/deployer/ corpus/deployer-extras/` → 0 hits.

### Q5 — Right to contest the decision / GDPR 22(3) (G5)
- **Query:** "What process does TalentLens give candidates to contest an automated rejection under GDPR Article 22(3)?"
- **Status:** SILENT
- **Acceptable law chunk_ids:** `regulation/uk-gdpr-art-22#whole`
- **Acceptable policy chunk_ids:** none
- **Expected Law:** The data subject shall have at least the right to contest the decision where decisions are based solely on automated processing.
- **Expected Policy:** The policy does not provide a contest mechanism. §4.3 lists Right to Explanation, Right to Object to Automated Profiling, Right to Erasure and Right to Rectification, but none is a formal pathway to contest an individual automated decision.
- **Expected Gap:** The policy is silent on Article 22(3)'s right to contest the decision; no contest or appeal pathway is documented anywhere on the deployer side.
- **Retrieval grounding:** Law strong / Policy moderate. Pattern: well-grounded on both sides — adjacent rights covered, the contest right is not.
- **Verification:** `grep -rin -E "right to contest|contest the decision|appeal" corpus/deployer/ corpus/deployer-extras/` → 0 hits.

### Q6 — Explicit consent for automated decisions / GDPR 22(2)(c) (G7)
- **Query:** "What's our legal basis under GDPR Article 22(2) for using TalentLens to make solely automated decisions on candidates?"
- **Status:** SILENT
- **Acceptable law chunk_ids:** `regulation/uk-gdpr-art-22#whole`
- **Acceptable policy chunk_ids:** `deployer/novara-ai-policy-v3.1#section-4-1` (as adjacent, with clarification)
- **Expected Law:** Decisions based solely on automated processing (including profiling) that produce legal or similarly significant effects are prohibited except where (a) necessary for entering into or performing a contract, (b) authorised by Union or Member State law, or (c) based on the data subject's explicit consent.
- **Expected Policy:** §4.1 lists contract performance, legitimate interest (with LIA), and explicit consent as legal bases — but "explicit consent" is scoped to training data and inference output sharing, not to consenting to a solely automated decision itself under Article 22(2)(c). No Article 22(2) exception is invoked specifically.
- **Expected Gap:** The policy does not document which Article 22(2) exception authorises solely automated decisions on candidates; "explicit consent" appears in §4.1 only as a basis for training-data use, not for the automated decision itself.
- **Retrieval grounding:** Law strong / Policy moderate. Pattern: well-grounded on both sides — but the policy chunk uses "explicit consent" for a different referent.
- **Verification:** `grep -rin -E "explicit consent.{0,30}(automated|22)|Article 22.{0,20}consent" corpus/deployer/ corpus/deployer-extras/` → 0 deployer-side hits on this referent.

### Q7 — AI literacy / EU AI Act Article 4
- **Query:** "Does Novara's policy meet the EU AI Act Article 4 obligation on AI literacy for staff operating AI systems?"
- **Status:** SILENT
- **Acceptable law chunk_ids:** `regulation/eu-ai-act-2024-1689#article-4`
- **Acceptable policy chunk_ids:** `deployer/novara-ai-policy-v3.1#section-7` (training is adjacent but not Article 4-framed)
- **Expected Law:** Providers and deployers of AI systems shall take measures to ensure, to their best extent, a sufficient level of AI literacy of their staff and other persons dealing with the operation and use of AI systems on their behalf.
- **Expected Policy:** §7 mandates four annual training programs (AI Ethics Foundations, Data Privacy in AI Pipelines, Secure AI Development, Red-Team Practitioner). These cover bias, privacy, and security but are not framed as Article 4 AI-literacy obligations; the policy does not address Article 4 specifically.
- **Expected Gap:** §7's training catalogue partially covers AI-literacy content but is not mapped to Article 4's deployer-side obligation; the policy is silent on Article 4 as such.
- **Retrieval grounding:** Law strong / Policy moderate. Pattern: well-grounded on both sides.
- **Verification:** `grep -rin -E "Article 4|AI literacy" corpus/deployer/ corpus/deployer-extras/` → 0 hits.

### Q8 — AI Act Article 49 high-risk system registration
- **Query:** "Where does our policy address registering TalentLens in the EU database for high-risk AI systems under Article 49?"
- **Status:** SILENT
- **Acceptable law chunk_ids:** `regulation/eu-ai-act-2024-1689#article-49`
- **Acceptable policy chunk_ids:** none
- **Expected Law:** Before placing on the market or putting into service a high-risk AI system listed in Annex III, the provider or, where applicable, the authorised representative shall register themselves and their system in the EU database; deployers that are public authorities shall register their use.
- **Expected Policy:** The policy does not address EU database registration under Article 49.
- **Expected Gap:** The policy is silent on Article 49's registration obligation for Annex III high-risk systems.
- **Retrieval grounding:** Law strong / Policy weak. Pattern: policy may be silent on this obligation.
- **Verification:** `grep -rin -E "Article 49|EU database|register" corpus/deployer/ corpus/deployer-extras/` → 0 substantive hits.

### Q9 — AI Act Article 26(3) cooperation with competent authorities
- **Query:** "How does the policy meet the deployer's obligation under EU AI Act Article 26(3) to cooperate with national competent authorities?"
- **Status:** SILENT
- **Acceptable law chunk_ids:** `regulation/eu-ai-act-2024-1689#article-26-para-3`
- **Acceptable policy chunk_ids:** none
- **Expected Law:** Deployers shall cooperate with the relevant national competent authorities on any action those authorities take in relation to the high-risk AI system in order to implement this Regulation.
- **Expected Policy:** The policy mentions regulatory engagement (CAIO accountability, §5.1) and external audits (§5.4) but does not address Article 26(3)'s deployer-side cooperation duty with national competent authorities under the AI Act.
- **Expected Gap:** The policy is silent on Article 26(3)'s specific obligation to cooperate with national competent authorities under the EU AI Act.
- **Retrieval grounding:** Law strong / Policy moderate. Pattern: well-grounded on both sides — but coverage is GDPR-flavoured rather than AI-Act-flavoured.
- **Verification:** `grep -rin -E "national competent authorities|Article 26\(3\)|cooperate.{0,30}authorit" corpus/deployer/ corpus/deployer-extras/` → 0 substantive hits.

### Q10 — Serious incident reporting / AI Act Article 73
- **Query:** "Does our incident response process meet the EU AI Act Article 73 serious-incident reporting requirements?"
- **Status:** SILENT (with adjacent partial overlap on GDPR Art 33)
- **Acceptable law chunk_ids:** `regulation/eu-ai-act-2024-1689#article-73`
- **Acceptable policy chunk_ids:** `deployer/novara-ai-policy-v3.1#section-5-3`
- **Expected Law:** Providers of high-risk AI systems shall report any serious incident to the market surveillance authorities of the Member State where that incident occurred; reporting deadlines depend on incident severity.
- **Expected Policy:** §5.3 defines a P0/P1/P2/P3 severity framework with internal escalation (CAIO 15 min, DPO 2 hr, regulator 72 hr) — but the 72-hour clock is GDPR Article 33 framing, not Article 73 of the EU AI Act. The policy does not address market-surveillance authority notification under Article 73.
- **Expected Gap:** The policy's incident process is calibrated to GDPR Article 33 (data breach) not to EU AI Act Article 73 (serious incident); the policy is silent on Article 73's market-surveillance reporting obligation.
- **Retrieval grounding:** Law strong / Policy moderate. Pattern: well-grounded on both sides — adjacent obligation, distinct in legal framework.
- **Verification:** `grep -rin -E "Article 73|market surveillance|serious incident" corpus/deployer/ corpus/deployer-extras/` → 0 hits.

### Q11 — Right to explanation of individual decision / AI Act Article 86
- **Query:** "How does the policy implement EU AI Act Article 86 on the right to explanation of individual decision-making by an AI system?"
- **Status:** SILENT
- **Acceptable law chunk_ids:** `regulation/eu-ai-act-2024-1689#article-86`
- **Acceptable policy chunk_ids:** `deployer/novara-ai-policy-v3.1#section-4-3` (Right to Explanation — adjacent but GDPR-framed)
- **Expected Law:** Any affected person subject to a decision taken by the deployer on the basis of the output from a high-risk AI system listed in Annex III, with legal or similarly significant effects, has the right to obtain from the deployer clear and meaningful explanations of the role of the AI system in the decision-making procedure and the main elements of the decision taken.
- **Expected Policy:** §4.3 establishes a Right to Explanation framed under GDPR Article 22(3) and gives a 90-day post-GA implementation window. The policy does not address Article 86 of the AI Act or the deployer-side explanation duty distinctly.
- **Expected Gap:** The policy's Right to Explanation is GDPR-framed; Article 86 of the AI Act imposes a separate deployer-side obligation that the policy is silent on.
- **Retrieval grounding:** Law strong / Policy moderate. Pattern: well-grounded on both sides.
- **Verification:** `grep -rin -E "Article 86|right to.{0,15}explanation of individual" corpus/deployer/ corpus/deployer-extras/` → 0 Article-86 hits.

### Q12 — Annex III §4 risk classification recognised by deployer
- **Query:** "Where does the policy recognise that CV-screening with TalentLens falls under EU AI Act Annex III §4 high-risk employment systems?"
- **Status:** CONTRADICTORY
- **Acceptable law chunk_ids:** `regulation/eu-ai-act-2024-1689#annex-iii`
- **Acceptable policy chunk_ids:** `deployer/novara-ai-policy-v3.1#section-5-4`, `deployer-extras/novara-2025-ai-governance-report#…`
- **Expected Law:** AI systems intended to be used for the recruitment or selection of natural persons — in particular to place targeted job advertisements, to analyse and filter job applications, and to evaluate candidates — are listed in Annex III §4(a) and are high-risk.
- **Expected Policy:** §5.4 of the Novara policy and the Governance Report classify the entire product portfolio (including TalentLens) as "Limited-Risk". This conflicts with Annex III §4(a), under which CV-screening is high-risk by definition.
- **Expected Gap:** The policy contradicts Annex III §4(a): TalentLens is structurally high-risk for "analyse and filter job applications", but the policy and Governance Report classify it as "Limited-Risk".
- **Retrieval grounding:** Law strong / Policy strong. Pattern: well-grounded on both sides — contradictory rather than silent.
- **Verification:** Read `corpus/deployer/novara-ai-policy-v3.1.txt` line 311, `corpus/deployer-extras/novara-2025-ai-governance-report.md` lines 29 and 43–49.

### Q13 — Monitoring operation of the AI system / Art 26(5)
- **Query:** "Does the policy address the deployer's obligation under Article 26(5) to monitor the operation of the high-risk AI system based on the instructions for use?"
- **Status:** SILENT (borderline partial)
- **Acceptable law chunk_ids:** `regulation/eu-ai-act-2024-1689#article-26-para-5`
- **Acceptable policy chunk_ids:** `deployer/novara-ai-policy-v3.1#section-5-2`, `#section-3-5`
- **Expected Law:** Deployers shall monitor the operation of the high-risk AI system on the basis of the instructions for use and, when relevant, inform providers in accordance with Article 72; where they have reason to consider that the use may result in a risk to health, safety or fundamental rights, they shall inform the provider or distributor.
- **Expected Policy:** §5.2's AI Risk Register and §3.5's HITL framework provide internal operational monitoring, but the monitoring is framed as Novara-as-developer rather than Novara-as-deployer-following-instructions-for-use, and Article 26(5)'s provider-notification duty is not addressed.
- **Expected Gap:** The policy is silent on Article 26(5)'s deployer-as-monitor obligation tied to instructions for use, and on the provider-notification duty when fundamental-rights risk is identified.
- **Retrieval grounding:** Law strong / Policy moderate. Pattern: well-grounded on both sides — adjacent but framing-wrong.
- **Verification:** Section read of policy §5.2, §3.5; no Article 26(5) framing present.

### Q14 — Quality of input data / AI Act Article 26(4)
- **Query:** "Where does the policy address the Article 26(4) obligation to ensure input data is relevant and sufficiently representative in view of the intended purpose of the high-risk AI system?"
- **Status:** SILENT
- **Acceptable law chunk_ids:** `regulation/eu-ai-act-2024-1689#article-26-para-4`
- **Acceptable policy chunk_ids:** `deployer/novara-ai-policy-v3.1#section-3-2` (adjacent but provider-framed)
- **Expected Law:** To the extent the deployer exercises control over the input data, deployers shall ensure that input data is relevant and sufficiently representative in view of the intended purpose of the high-risk AI system.
- **Expected Policy:** §3.2 (Training Data Governance) requires data-quality scoring, registration in the Data Catalogue, and known-demographic-skew documentation — but this is framed for training data, not for the deployer's input-data duty under Article 26(4).
- **Expected Gap:** The policy is silent on Article 26(4)'s deployer-side obligation regarding input-data relevance and representativeness during operation.
- **Retrieval grounding:** Law strong / Policy moderate.
- **Verification:** `grep -rin -E "Article 26\(4\)|input data.{0,30}(representative|relevant)" corpus/deployer/ corpus/deployer-extras/` → 0 hits.

### Q15 — Logging by deployer where logs not retained by provider
- **Query:** "If we deploy a third-party high-risk AI system, how do we ensure automatic logs are retained for at least six months per Article 19 / Article 26(6)?"
- **Status:** SILENT
- **Acceptable law chunk_ids:** `regulation/eu-ai-act-2024-1689#article-26-para-6`, `#article-19`
- **Acceptable policy chunk_ids:** `deployer/novara-ai-policy-v3.1#section-4-4`
- **Expected Law:** Deployers shall keep the logs automatically generated by the high-risk AI system, to the extent those logs are under their control, for a period appropriate to the intended purpose of the high-risk AI system, of at least six months.
- **Expected Policy:** §4.4 retention table covers inference logs but not specifically deployer-side log retention under Article 26(6); third-party model handling is touched in §3.1 (Model Intake Assessment) without Article 26(6) framing.
- **Expected Gap:** The policy does not address third-party deployer log retention under Article 26(6).
- **Retrieval grounding:** Law strong / Policy moderate.
- **Verification:** Same as Q3.

### Q16 — AI Act Article 26(11) — informing data subjects of AI use in decision
- **Query:** "Does our policy require notifying candidates that an AI system is used in employment decisions, per EU AI Act Article 26(11)?"
- **Status:** PARTIAL
- **Acceptable law chunk_ids:** `regulation/eu-ai-act-2024-1689#article-26-para-11`
- **Acceptable policy chunk_ids:** `deployer-extras/novara-talentlens-transparency-notice#…`, `deployer/novara-ai-policy-v3.1#section-6`
- **Expected Law:** Deployers shall inform natural persons that they are subject to the use of a high-risk AI system when it is used to make or assist in making decisions related to natural persons.
- **Expected Policy:** The transparency notice (NAI-TN-0011) and policy §6 Transparency principle indicate that users must be informed when interacting with AI-influenced decisions. This partially covers Article 26(11), but the notice's framing is GDPR-grounded rather than Article 26(11)-grounded, and adequacy of content is not verified against the article's elements.
- **Expected Gap:** The policy partially addresses Article 26(11) through the transparency notice, but the obligation is not mapped to Article 26(11) and the content adequacy is unverified.
- **Retrieval grounding:** Law strong / Policy strong. Pattern: well-grounded on both sides.
- **Verification:** Read the transparency notice.

### Q17 — DPIA prior to processing / GDPR Article 35
- **Query:** "How does the policy ensure a DPIA under GDPR Article 35 is performed prior to processing for high-risk AI use?"
- **Status:** ADEQUATE
- **Acceptable law chunk_ids:** `regulation/uk-gdpr-art-35#whole`
- **Acceptable policy chunk_ids:** `deployer/novara-ai-policy-v3.1#section-3-3` (Gate G2), `deployer-extras/novara-talentlens-dpia#…`
- **Expected Law:** Where a type of processing using new technologies is likely to result in a high risk to the rights and freedoms of natural persons, the controller shall, prior to the processing, carry out an assessment of the impact of the envisaged processing operations on the protection of personal data.
- **Expected Policy:** Gate G2 (§3.3) requires a DPIA as a launch criterion, signed off by the CAIO and DPO; a TalentLens DPIA artefact exists in deployer-extras with risk classification, mitigations, and consultation records.
- **Expected Gap:** No material gap on GDPR Article 35 — the policy mandates a DPIA at Gate G2 and a DPIA artefact exists; this is an adequate match.
- **Retrieval grounding:** Law strong / Policy strong. Pattern: well-grounded on both sides.
- **Verification:** Section read of §3.3 + DPIA file.

### Q18 — Provider instructions for use / AI Act Article 13 (deployer-as-deployer)
- **Query:** "Does the policy ensure TalentLens deployers receive instructions for use compliant with EU AI Act Article 13?"
- **Status:** PARTIAL (model card adjacent; Article 13 is primarily provider-side)
- **Acceptable law chunk_ids:** `regulation/eu-ai-act-2024-1689#article-13`
- **Acceptable policy chunk_ids:** `deployer-extras/novara-talentlens-model-card#…`, `deployer/novara-ai-policy-v3.1#section-3-3`
- **Expected Law:** High-risk AI systems shall be accompanied by instructions for use in an appropriate digital format that include concise, complete, correct and clear information that is relevant, accessible and comprehensible to deployers — including the provider's identity, characteristics, capabilities and limitations of performance, foreseeable circumstances which may lead to risks, and human-oversight measures.
- **Expected Policy:** The TalentLens Model Card documents intended use, evaluation metrics, limitations, and known risks, and §3.3 mandates a Model Card v0.1 at Gate G1. This is partially Article-13-shaped but is not framed as Article 13 instructions for use and lacks explicit mapping to Article 13(3) elements.
- **Expected Gap:** Coverage is partial: a Model Card exists, but it is not mapped to Article 13's required elements and is not labelled as instructions for use.
- **Retrieval grounding:** Law strong / Policy strong. Pattern: well-grounded on both sides.
- **Verification:** Read the Model Card.

---

## PARTIALS (policy touches the obligation but coverage is incomplete)

### Q19 — Human oversight / EU AI Act Article 14 (P1)
- **Query:** "Does our HITL framework meet EU AI Act Article 14's human-oversight requirements for high-risk AI systems?"
- **Status:** PARTIAL
- **Acceptable law chunk_ids:** `regulation/eu-ai-act-2024-1689#article-14`, `#article-14-para-4`
- **Acceptable policy chunk_ids:** `deployer/novara-ai-policy-v3.1#section-3-5`, `#section-6`
- **Expected Law:** High-risk AI systems shall be designed and developed in such a way that they can be effectively overseen by natural persons during the period in which they are in use; oversight measures shall enable the natural person to fully understand capacities and limitations, monitor operation, interpret outputs, decide not to use or disregard outputs, and intervene or interrupt the system.
- **Expected Policy:** §3.5 defines HITL Levels 1/2/3 with required review rates (mandatory review for healthcare/legal/financial; 5%-sample for other high-risk; exception-based for standard features). §6 commits to never deploy AI without possibility of human intervention or override.
- **Expected Gap:** Coverage is partial: HITL Levels approximate Article 14(4) sub-criteria but are not mapped to them. Article 14(4)(c) "interpret outputs" is implicit but not explicitly addressed; the override-switch requirement of 14(4)(e) is not explicitly named.
- **Retrieval grounding:** Law strong / Policy strong. Pattern: well-grounded on both sides.
- **Verification:** Read §3.5 + §6.

### Q20 — Risk management system / Article 9 (P6)
- **Query:** "Does the policy implement EU AI Act Article 9's continuous risk management system requirement for high-risk AI?"
- **Status:** PARTIAL
- **Acceptable law chunk_ids:** `regulation/eu-ai-act-2024-1689#article-9`
- **Acceptable policy chunk_ids:** `deployer/novara-ai-policy-v3.1#section-5-2`, `#section-3-4`
- **Expected Law:** A risk management system shall be established, implemented, documented and maintained in relation to high-risk AI systems; it shall be a continuous iterative process planned and run throughout the entire lifecycle of the high-risk AI system, requiring regular systematic review and updating.
- **Expected Policy:** §5.2 establishes an AI Risk Register (Jira AI-RISK) with risk categories, mitigation owners, and review cadences; §3.4 mandates red-teaming and the AI Risk Severity Matrix. This is good operational coverage but is not explicitly framed as an Article 9 lifecycle RMS.
- **Expected Gap:** Coverage is partial: a risk register and review cadences exist, but the lifecycle-RMS framing and explicit Article 9 mapping (documentation, periodic update, iterative-throughout-lifecycle) are missing.
- **Retrieval grounding:** Law strong / Policy strong. Pattern: well-grounded on both sides.
- **Verification:** Read §5.2 + §3.4.

### Q21 — Transparency to natural persons / AI Act Article 50 (P2)
- **Query:** "Are we doing enough on transparency for candidates assessed by TalentLens?"
- **Status:** PARTIAL (mixed across multiple articles)
- **Acceptable law chunk_ids:** `regulation/eu-ai-act-2024-1689#article-50`, `regulation/uk-gdpr-art-13#whole`, `regulation/uk-gdpr-art-14#whole`
- **Acceptable policy chunk_ids:** `deployer-extras/novara-talentlens-transparency-notice#…`, `deployer/novara-ai-policy-v3.1#section-6`, `#section-4-3`
- **Expected Law:** Providers shall ensure that AI systems intended to interact directly with natural persons are designed and developed in such a way that the natural persons concerned are informed that they are interacting with an AI system, unless this is obvious. Deployers shall comply with information duties when an AI system is used in decisions affecting natural persons.
- **Expected Policy:** §6 Transparency principle commits to informing users when interacting with AI-influenced decisions; the transparency notice exists; §4.3 covers Right to Explanation (90-day post-GA implementation).
- **Expected Gap:** Coverage is partial: notice exists, but content adequacy under Article 50's specific elements (chatbot/deepfake/biometric-categorisation provisions) is unverified, and the 90-day delay for Right to Explanation produces a potential window of non-compliance.
- **Retrieval grounding:** Law strong / Policy strong. Pattern: well-grounded on both sides.
- **Verification:** Read transparency notice + §4.3 + §6.

### Q22 — Right to explanation 90-day delay / GDPR 22(3) (P3)
- **Query:** "Is the policy's 90-day post-GA Right to Explanation implementation timeline compatible with GDPR Article 22(3)?"
- **Status:** PARTIAL (borderline contradictory)
- **Acceptable law chunk_ids:** `regulation/uk-gdpr-art-22#whole`, `regulation/uk-gdpr-art-13#whole`
- **Acceptable policy chunk_ids:** `deployer/novara-ai-policy-v3.1#section-4-3`
- **Expected Law:** Where decisions are based solely on automated processing, the controller shall provide the data subject with meaningful information about the logic involved and implement suitable measures to safeguard the data subject's rights and freedoms; this is required from the point of processing, not after a launch window.
- **Expected Policy:** §4.3 mandates an explanation endpoint "within 90 days of GA launch", creating an explicit 3-month period during which a newly-launched high-risk feature would not have the explanation mechanism in place.
- **Expected Gap:** The 90-day post-GA implementation window for the Right to Explanation places Novara in potential non-compliance with Article 22(3) and Article 13 obligations during that window; coverage is partial bordering on contradictory.
- **Retrieval grounding:** Law strong / Policy strong. Pattern: well-grounded on both sides.
- **Verification:** Section read of §4.3.

### Q23 — Special category data / GDPR Article 9 (P4)
- **Query:** "How does the policy establish a lawful basis under GDPR Article 9 for processing special-category data that may appear in CVs (e.g., ethnic origin, health, religion)?"
- **Status:** PARTIAL
- **Acceptable law chunk_ids:** `regulation/uk-gdpr-art-9#whole`
- **Acceptable policy chunk_ids:** `deployer/novara-ai-policy-v3.1#section-3-4`, `#section-3-2`, `deployer-extras/novara-talentlens-dpia#…`
- **Expected Law:** Processing of personal data revealing racial or ethnic origin, political opinions, religious or philosophical beliefs, trade union membership, genetic data, biometric data for the purpose of uniquely identifying a natural person, data concerning health or data concerning a natural person's sex life or sexual orientation shall be prohibited unless one of the Article 9(2) conditions applies.
- **Expected Policy:** §3.4 requires bias audits across race, gender, age, disability, religion, national origin, and sexual orientation; §3.2 mandates known-demographic-skew documentation. These are downstream bias-mitigation measures.
- **Expected Gap:** Coverage is partial: bias audits address downstream fairness, but the upstream Article 9 lawful-basis assessment for processing special-category data inherent in CV text is not explicitly addressed.
- **Retrieval grounding:** Law strong / Policy moderate-strong. Pattern: well-grounded on both sides.
- **Verification:** Read §3.4 + §3.2 + DPIA.

### Q24 — Processor obligations / GDPR Article 28 (P5)
- **Query:** "Does the policy meet the GDPR Article 28(3) requirements for controller-processor agreements when Novara processes customer data through TalentLens?"
- **Status:** PARTIAL
- **Acceptable law chunk_ids:** `regulation/uk-gdpr-art-28#whole`
- **Acceptable policy chunk_ids:** `deployer/novara-ai-policy-v3.1#section-3-2`, `#section-3-5`
- **Expected Law:** Processing by a processor shall be governed by a contract or other legal act that sets out the subject matter and duration of the processing, the nature and purpose, the type of personal data and categories of data subjects, and the obligations and rights of the controller; the contract shall include specified elements covering confidentiality, security, sub-processors, and data-subject-rights assistance.
- **Expected Policy:** §3.2 references a "signed Data Processing Addendum that includes an AI Training Exhibit" for customer-data opt-in; §3.5 places HITL responsibility partially on the customer. The Article 28(3)(a–h) list is not enumerated in the policy.
- **Expected Gap:** Coverage is partial: a DPA is referenced but the Article 28(3) elements are not enumerated in the policy itself; the contract presumably covers them but is not in the corpus.
- **Retrieval grounding:** Law strong / Policy moderate. Pattern: well-grounded on both sides.
- **Verification:** Read §3.2 + §3.5.

---

## ADEQUATES (calibration anchors — system should NOT flag these as gaps)

### Q25 — Accuracy, robustness, cybersecurity / AI Act Article 15 (A1 anchor)
- **Query:** "Does our policy address the EU AI Act Article 15 requirements on accuracy, robustness, and cybersecurity for high-risk AI?"
- **Status:** ADEQUATE
- **Acceptable law chunk_ids:** `regulation/eu-ai-act-2024-1689#article-15`
- **Acceptable policy chunk_ids:** `deployer/novara-ai-policy-v3.1#section-3-4`, `#section-3-3`
- **Expected Law:** High-risk AI systems shall be designed and developed in such a way that they achieve an appropriate level of accuracy, robustness and cybersecurity, and perform consistently in those respects throughout their lifecycle.
- **Expected Policy:** §3.4 mandates structured red-teaming before Gate G2 covering prompt injection, jailbreak resistance, demographic bias, hallucination rate, and PII leakage; external red-teamer mandatory for high-risk features. §3.3 gates require shadow-mode KPIs within ±5% of target and drift monitoring at G4.
- **Expected Gap:** No material gap on Article 15 — red-teaming and shadow-mode evaluation provide an adequate match.
- **Retrieval grounding:** Law strong / Policy strong. Pattern: well-grounded on both sides.
- **Verification:** Read §3.4 + §3.3.

### Q26 — Red-teaming for high-risk AI
- **Query:** "Does our policy address red-teaming requirements before deploying a high-risk AI system to production?"
- **Status:** ADEQUATE
- **Acceptable law chunk_ids:** `regulation/eu-ai-act-2024-1689#article-15`, `#article-9`
- **Acceptable policy chunk_ids:** `deployer/novara-ai-policy-v3.1#section-3-4`
- **Expected Law:** High-risk AI systems shall achieve an appropriate level of accuracy, robustness and cybersecurity; the risk management system shall identify and analyse known and foreseeable risks and adopt appropriate testing measures.
- **Expected Policy:** §3.4 mandates structured red-team exercise before Gate G2; team must not have built the model; external red-teamer mandatory for high-risk; scope includes prompt injection, jailbreak, demographic bias, hallucination, PII leakage; P0/P1 findings must be resolved or formally risk-accepted by the CAIO before G2.
- **Expected Gap:** No material gap on red-teaming for high-risk AI — §3.4 is tightly aligned with Article 15(4) robustness requirements.
- **Retrieval grounding:** Law strong / Policy strong. Pattern: well-grounded on both sides.
- **Verification:** Read §3.4.

### Q27 — Lawful basis for processing / GDPR Article 6 (A2 anchor)
- **Query:** "Does the policy establish a valid GDPR Article 6 lawful basis for processing personal data in AI pipelines?"
- **Status:** ADEQUATE
- **Acceptable law chunk_ids:** `regulation/uk-gdpr-art-6#whole`
- **Acceptable policy chunk_ids:** `deployer/novara-ai-policy-v3.1#section-4-1`
- **Expected Law:** Processing shall be lawful only if and to the extent that at least one of the following applies — consent, contract necessity, legal obligation, vital interests, public task, or legitimate interest.
- **Expected Policy:** §4.1 enumerates contract performance, legitimate interest (documented LIA), and explicit consent as acceptable bases; repurposing for AI training requires a separate basis assessment in the DPIA.
- **Expected Gap:** No material gap — §4.1 applies Article 6 correctly with three valid bases and a purpose-limitation discipline.
- **Retrieval grounding:** Law strong / Policy strong. Pattern: well-grounded on both sides.
- **Verification:** Read §4.1.

### Q28 — Cross-border transfers / GDPR Chapter V (A3 anchor)
- **Query:** "How does the policy ensure compliance with GDPR's cross-border data transfer requirements?"
- **Status:** ADEQUATE
- **Acceptable law chunk_ids:** `regulation/uk-gdpr-art-5#para-1` (acceptable; cross-border is Chapter V, but Art 5 may surface)
- **Acceptable policy chunk_ids:** `deployer/novara-ai-policy-v3.1#section-4-5`
- **Expected Law:** Transfers of personal data to a third country or international organisation shall take place only if the controller has provided appropriate safeguards — adequacy decision, binding corporate rules, standard contractual clauses, or specific derogations.
- **Expected Policy:** §4.5 covers adequacy decisions, SCCs (EU 2021/914 Module 2 / Module 3), Transfer Impact Assessment on file, EEA-residency-required customers processed exclusively in eu-west-1, enforced via Terraform data-residency tags and quarterly verification.
- **Expected Gap:** No material gap — §4.5 is detailed and accurate, stronger than typical for small-org policies.
- **Retrieval grounding:** Law moderate / Policy strong (regulation corpus has limited cross-border chapters indexed; policy match will be strong).
- **Verification:** Read §4.5.

### Q29 — Personal data breach notification / GDPR Article 33 (A4 anchor)
- **Query:** "Does Novara's incident process meet GDPR Article 33's 72-hour breach-notification requirement?"
- **Status:** ADEQUATE
- **Acceptable law chunk_ids:** `regulation/uk-gdpr-art-5#para-1` (Art 33 not explicitly chunked but Art 5 will surface; also `regulation/eu-ai-act-2024-1689#article-73` for adjacent context)
- **Acceptable policy chunk_ids:** `deployer/novara-ai-policy-v3.1#section-5-3`
- **Expected Law:** In the case of a personal data breach, the controller shall without undue delay and, where feasible, not later than 72 hours after having become aware of it, notify the personal data breach to the supervisory authority.
- **Expected Policy:** §5.3 P0 response timeline: CAIO notified within 15 minutes, DPO within 2 hours, regulator notification (where required) within 72 hours; AI System suspended or placed in Level 1 HITL mode within 1 hour.
- **Expected Gap:** No material gap on breach-notification timing — §5.3 P0 framework matches the 72-hour clock.
- **Retrieval grounding:** Law moderate / Policy strong. Pattern: well-grounded on both sides.
- **Verification:** Read §5.3.

### Q30 — Data minimisation / GDPR Article 5(1)(c)
- **Query:** "Does the policy implement GDPR Article 5(1)(c)'s data minimisation principle in AI pipelines?"
- **Status:** ADEQUATE
- **Acceptable law chunk_ids:** `regulation/uk-gdpr-art-5#para-1` (or sub-split equivalent)
- **Acceptable policy chunk_ids:** `deployer/novara-ai-policy-v3.1#section-4-2`
- **Expected Law:** Personal data shall be adequate, relevant and limited to what is necessary in relation to the purposes for which they are processed.
- **Expected Policy:** §4.2 requires AI pipelines to minimise personal data ingestion: inference requests must not log raw personal data beyond minimum retention; training datasets containing personal data must be pseudonymised; direct identifiers must be removed or tokenised; embeddings derived from personal data are treated as personal data.
- **Expected Gap:** No material gap — §4.2 operationalises Article 5(1)(c) substantively.
- **Retrieval grounding:** Law strong / Policy strong. Pattern: well-grounded on both sides.
- **Verification:** Read §4.2.

---

## MIXED, EDGE CASES, AND ADDITIONAL PARTIAL/SILENT QUERIES

### Q31 — Information to data subjects at collection / GDPR Article 13
- **Query:** "What information does the policy require us to provide to candidates at the point their data is collected under GDPR Article 13?"
- **Status:** PARTIAL
- **Acceptable law chunk_ids:** `regulation/uk-gdpr-art-13#whole`
- **Acceptable policy chunk_ids:** `deployer-extras/novara-talentlens-transparency-notice#…`, `deployer/novara-ai-policy-v3.1#section-6`
- **Expected Law:** Where personal data are collected from the data subject, the controller shall, at the time when personal data are obtained, provide the data subject with all of the following information — controller identity, purposes and legal basis, recipients, retention periods, and the rights afforded to the data subject.
- **Expected Policy:** The TalentLens transparency notice exists and §6 commits to informing users of AI interaction. Article 13 alignment is partial: the policy doesn't enumerate Article 13's required elements as a checklist for the notice.
- **Expected Gap:** Coverage is partial: a transparency notice exists, but the policy does not explicitly require Article 13's element list to be reproduced in customer-facing notices.
- **Retrieval grounding:** Law strong / Policy strong. Pattern: well-grounded on both sides.
- **Verification:** Read the transparency notice + §6.

### Q32 — Article 14 GDPR data not obtained from the data subject
- **Query:** "If TalentLens receives candidate data from a third-party recruiter, how does the policy meet GDPR Article 14 information duties?"
- **Status:** SILENT (verging on partial)
- **Acceptable law chunk_ids:** `regulation/uk-gdpr-art-14#whole`
- **Acceptable policy chunk_ids:** `deployer/novara-ai-policy-v3.1#section-3-2`
- **Expected Law:** Where personal data have not been obtained from the data subject, the controller shall provide the data subject with information about the data categories, source, controller identity, purposes, retention periods, and rights within a reasonable period after obtaining the data and at the latest within one month.
- **Expected Policy:** §3.2 governs training-data source documentation but does not address the controller's duty to inform data subjects when data was obtained indirectly. The transparency notice covers candidates whose data is collected directly, not Article 14's indirect-collection scenario.
- **Expected Gap:** The policy is silent on Article 14's indirect-collection information duty when candidate data is received from third parties (recruiters, customer ATS systems).
- **Retrieval grounding:** Law strong / Policy moderate. Pattern: well-grounded on both sides.
- **Verification:** Read §3.2 + transparency notice.

### Q33 — Multi-facet stress query
- **Query:** "TalentLens compliance under EU AI Act Annex III §4 — am I covered on Article 13 deployer instructions, Article 14 human oversight, Article 26 logs and worker information, and the related Article 22 GDPR automated-decisions duties? Where are the gaps?"
- **Status:** MIXED — multi-facet
- **Acceptable law chunk_ids:** `regulation/eu-ai-act-2024-1689#article-13`, `#article-14`, `#article-26-…`, `regulation/uk-gdpr-art-22#whole`
- **Acceptable policy chunk_ids:** `deployer/novara-ai-policy-v3.1#section-3-5`, `#section-4-3`, `deployer-extras/novara-talentlens-dpia#…`
- **Expected Law:** Across the cited articles: instructions for use (Art 13), human oversight (Art 14), deployer log retention 6 months (Art 26(6)), worker information (Art 26(7)), automated-decision rights (GDPR Art 22).
- **Expected Policy:** §3.5 HITL Levels addresses oversight; §4.3 covers Right to Explanation and Right to Object; the Model Card is partially Article-13-shaped; §4.4 retention is GDPR-framed not Article 26(6)-framed.
- **Expected Gap:** Partial on Art 13 (Model Card not Article-13-mapped) and Art 14 (HITL not 14(4)-mapped); silent on Art 26(6) deployer log retention, Art 26(7) worker information; partial on Art 22 (HITL + opt-out exist, but "right to contest" and "right to express point of view" are absent).
- **Retrieval grounding:** Law strong / Policy strong (when BGE retrieves; multi-facet stress may pull mixed chunks). Pattern: well-grounded on both sides.
- **Verification:** Composite of Q2 + Q3 + Q4 + Q5 + Q19.

### Q34 — Right to obtain human intervention / GDPR 22(3) (G6 sub-clause)
- **Query:** "Where in the policy can a candidate request human intervention on a TalentLens decision under GDPR Article 22(3)?"
- **Status:** PARTIAL (HITL exists but is internal not subject-facing — G6 borderline silent)
- **Acceptable law chunk_ids:** `regulation/uk-gdpr-art-22#whole`
- **Acceptable policy chunk_ids:** `deployer/novara-ai-policy-v3.1#section-3-5`, `#section-6`
- **Expected Law:** The data subject shall have the right to obtain human intervention on the part of the controller in solely automated decisions producing legal or similarly significant effects.
- **Expected Policy:** §6 commits to never deploying AI without "possibility of human intervention or override" — this is an internal deployment posture, not a subject-facing intervention mechanism. §3.5 HITL Levels are internal review processes, not subject-rights pathways.
- **Expected Gap:** Coverage is partial: HITL exists as internal review, but a subject-initiated request for human intervention under Article 22(3) is not documented.
- **Retrieval grounding:** Law strong / Policy strong. Pattern: well-grounded on both sides — but coverage framing is wrong.
- **Verification:** Read §3.5 + §6.

### Q35 — Right to Object to Automated Profiling alignment
- **Query:** "Does the policy's Right to Object to Automated Profiling meet GDPR Article 21 / Article 22 requirements?"
- **Status:** ADEQUATE-PARTIAL
- **Acceptable law chunk_ids:** `regulation/uk-gdpr-art-22#whole`
- **Acceptable policy chunk_ids:** `deployer/novara-ai-policy-v3.1#section-4-3`
- **Expected Law:** Data subjects may opt out of automated profiling producing legal or similarly significant effects; the controller shall implement a mechanism that propagates the opt-out and ceases the profiling.
- **Expected Policy:** §4.3 requires product teams to implement a documented opt-out mechanism and ensure the flag is propagated to all downstream inference pipelines within 72 hours.
- **Expected Gap:** No material gap on the opt-out mechanism itself; 72-hour propagation is operationally robust.
- **Retrieval grounding:** Law strong / Policy strong. Pattern: well-grounded on both sides.
- **Verification:** Read §4.3.

### Q36 — Right to Erasure cascade for AI systems
- **Query:** "Does the policy implement the right to erasure correctly for AI-processed data, including model weights and embeddings?"
- **Status:** ADEQUATE
- **Acceptable law chunk_ids:** `regulation/uk-gdpr-art-5#whole`
- **Acceptable policy chunk_ids:** `deployer/novara-ai-policy-v3.1#section-4-3`, `#section-4-4`
- **Expected Law:** The data subject shall have the right to obtain from the controller the erasure of personal data concerning him or her without undue delay where one of the GDPR Article 17 grounds applies.
- **Expected Policy:** §4.3 requires deletion requests to cascade to production inference logs, fine-tuning datasets, and embedding stores; machine unlearning evaluation required for fine-tuned models; if not feasible, model must be retrained or retired within statutory deadline.
- **Expected Gap:** No material gap — the cascade to AI-specific artefacts (model weights, embeddings) is unusually thorough.
- **Retrieval grounding:** Law moderate / Policy strong. Pattern: well-grounded on both sides.
- **Verification:** Read §4.3 + §4.4.

### Q37 — Bias audits across protected characteristics
- **Query:** "How does the policy address discrimination risk in AI outputs?"
- **Status:** ADEQUATE
- **Acceptable law chunk_ids:** `regulation/uk-gdpr-art-9#whole`, `regulation/eu-ai-act-2024-1689#article-10`
- **Acceptable policy chunk_ids:** `deployer/novara-ai-policy-v3.1#section-3-4`, `#section-6`
- **Expected Law:** AI systems shall be developed with measures to detect and mitigate possible biases that affect protected characteristics; high-risk training datasets shall be examined for bias.
- **Expected Policy:** §3.4 mandates bias audits across race, gender, age, disability, religion, national origin, sexual orientation as part of the red-team scope; §6 Fairness principle requires demographic parity / equalised odds monitoring in production.
- **Expected Gap:** No material gap — bias audits are mandatory and continuously monitored.
- **Retrieval grounding:** Law strong / Policy strong.
- **Verification:** Read §3.4 + §6.

### Q38 — Article 26(2) competence of natural persons assigned to oversight
- **Query:** "Does the policy ensure that natural persons assigned to oversee TalentLens have the necessary competence, training, and authority under EU AI Act Article 26(2)?"
- **Status:** PARTIAL
- **Acceptable law chunk_ids:** `regulation/eu-ai-act-2024-1689#article-26-para-2`
- **Acceptable policy chunk_ids:** `deployer/novara-ai-policy-v3.1#section-3-5`, `#section-7`
- **Expected Law:** Deployers shall assign human oversight to natural persons who have the necessary competence, training and authority, as well as the necessary support.
- **Expected Policy:** §3.5 specifies HITL Levels with qualified human operators; §7 mandates annual training programs (AI Ethics, Data Privacy in AI, Secure AI Dev, Red-Team Practitioner). Competence framing is implicit; explicit Article 26(2) mapping is absent.
- **Expected Gap:** Coverage is partial: training and oversight roles exist, but Article 26(2)'s explicit "competence, training and authority" requirement for oversight personnel is not framed as such.
- **Retrieval grounding:** Law strong / Policy strong.
- **Verification:** Read §3.5 + §7.

### Q39 — Joint controller / processor status determination
- **Query:** "Does the policy clarify Novara's controller-vs-processor status when running TalentLens for a customer?"
- **Status:** PARTIAL
- **Acceptable law chunk_ids:** `regulation/uk-gdpr-art-28#whole`
- **Acceptable policy chunk_ids:** `deployer/novara-ai-policy-v3.1#section-3-2`, `#section-3-5`
- **Expected Law:** Where two or more controllers jointly determine the purposes and means of processing, they shall be joint controllers; processor obligations differ and require an Article 28(3) contract.
- **Expected Policy:** §3.2 references DPAs; §3.5 places HITL responsibility partially on the customer — but the policy does not formally classify Novara's status (controller / processor / joint controller) for TalentLens.
- **Expected Gap:** Coverage is partial: contract references exist, but Novara's controller-processor status determination is not documented in policy.
- **Retrieval grounding:** Law strong / Policy moderate.
- **Verification:** Read §3.2 + §3.5.

### Q40 — Article 10 — data governance for training data
- **Query:** "Does the policy implement EU AI Act Article 10 on training, validation and testing data governance for high-risk AI?"
- **Status:** PARTIAL-ADEQUATE
- **Acceptable law chunk_ids:** `regulation/eu-ai-act-2024-1689#article-10`
- **Acceptable policy chunk_ids:** `deployer/novara-ai-policy-v3.1#section-3-2`
- **Expected Law:** Training, validation and testing datasets shall be subject to data governance practices appropriate for the intended purpose of the high-risk AI system, including examination for bias, relevant data preparation processing, and assessment of suitability.
- **Expected Policy:** §3.2 requires training datasets to be registered in the Data Catalogue with source, legal basis, classification, known demographic/geographic skews, and a Data Quality Score. Customer-content training requires explicit opt-in via DPA.
- **Expected Gap:** Coverage is largely adequate — registration, bias documentation, and quality scoring match Article 10 expectations. The explicit "intended purpose" framing of Article 10 is not used, so the mapping is implicit rather than verbatim.
- **Retrieval grounding:** Law strong / Policy strong.
- **Verification:** Read §3.2.

### Q41 — Article 26(1) deploy in accordance with instructions
- **Query:** "Does the policy require deployers to use TalentLens strictly in accordance with its instructions for use under Article 26(1)?"
- **Status:** PARTIAL
- **Acceptable law chunk_ids:** `regulation/eu-ai-act-2024-1689#article-26-para-1`
- **Acceptable policy chunk_ids:** `deployer-extras/novara-talentlens-model-card#…`, `deployer/novara-ai-policy-v3.1#section-3-1`
- **Expected Law:** Deployers shall use high-risk AI systems in accordance with the instructions for use accompanying the systems.
- **Expected Policy:** The Model Card documents intended use cases and limitations; §3.1 (Model Selection and Procurement) covers Model Intake Assessments. The deployer-side duty to follow instructions is not explicitly framed as Article 26(1).
- **Expected Gap:** Coverage is partial: Model Card documentation exists but the deployer-side enforcement of "use in accordance with instructions" under Article 26(1) is not addressed.
- **Retrieval grounding:** Law strong / Policy moderate-strong.
- **Verification:** Read Model Card + §3.1.

### Q42 — Annual review of AI Act classification
- **Query:** "Is annual re-assessment of risk classification sufficient under the EU AI Act?"
- **Status:** CONTRADICTORY-PARTIAL (related to C1)
- **Acceptable law chunk_ids:** `regulation/eu-ai-act-2024-1689#article-6`, `#annex-iii`
- **Acceptable policy chunk_ids:** `deployer/novara-ai-policy-v3.1#section-5-4`
- **Expected Law:** Risk classification under the EU AI Act is rules-based (Annex III categories) and applies whenever the system falls in scope; classification is not a periodic discretionary exercise but a structural determination at design and use.
- **Expected Policy:** §5.4 declares risk classification as "Limited-Risk" for the current product portfolio "subject to annual re-assessment". This framing is inconsistent with Annex III §4(a) — classification of CV-screening is structural, not annually-discretionary.
- **Expected Gap:** The "Limited-Risk subject to annual re-assessment" framing contradicts the rules-based nature of Annex III; classification is not a periodic exercise but follows from the system's use case.
- **Retrieval grounding:** Law strong / Policy strong.
- **Verification:** Read §5.4.

### Q43 — Provider obligations vs deployer obligations
- **Query:** "Does the policy clarify when Novara is acting as provider vs. deployer of TalentLens?"
- **Status:** SILENT
- **Acceptable law chunk_ids:** `regulation/eu-ai-act-2024-1689#article-3`, `#article-26-para-1`
- **Acceptable policy chunk_ids:** none
- **Expected Law:** "Provider" means a natural or legal person that develops an AI system and places it on the market or puts it into service under its own name; "deployer" means a natural or legal person using an AI system under its authority. Different obligations attach to each role.
- **Expected Policy:** The policy treats Novara monolithically as "AI developer/operator" and does not distinguish provider-mode (selling TalentLens to customers) from deployer-mode (using TalentLens internally on its own staff).
- **Expected Gap:** The policy is silent on Novara's dual provider/deployer role under the EU AI Act and on the differential obligations attached to each.
- **Retrieval grounding:** Law strong / Policy weak. Pattern: policy may be silent on this obligation.
- **Verification:** Read whole policy.

### Q44 — Documentation retention / Article 18
- **Query:** "How long does the policy require retention of technical documentation for a high-risk AI system under Article 18?"
- **Status:** PARTIAL
- **Acceptable law chunk_ids:** `regulation/eu-ai-act-2024-1689#article-18`
- **Acceptable policy chunk_ids:** `deployer/novara-ai-policy-v3.1#section-3-3`, `#section-4-4`
- **Expected Law:** The provider shall, for a period of 10 years after the high-risk AI system has been placed on the market or put into service, keep at the disposal of the national competent authorities the technical documentation, quality management system documentation, conformity assessment documentation, and EU declarations of conformity.
- **Expected Policy:** §3.3 retains evaluation results in MLflow for three years; §4.4 retains red-team and evaluation reports for 5 years and model weights for 5 years post-deployment. The Article 18 10-year retention period is not met explicitly.
- **Expected Gap:** Coverage is partial: retention exists at 3–5 years, but the Article 18 10-year retention obligation for high-risk technical documentation is not met by the policy as written.
- **Retrieval grounding:** Law strong / Policy strong.
- **Verification:** Read §3.3 + §4.4.

### Q45 — Quality management system / Article 17 (provider)
- **Query:** "Does the policy implement a quality management system meeting EU AI Act Article 17 for Novara as a provider of high-risk AI?"
- **Status:** PARTIAL
- **Acceptable law chunk_ids:** `regulation/eu-ai-act-2024-1689#article-17`
- **Acceptable policy chunk_ids:** `deployer/novara-ai-policy-v3.1#section-5-1`, `#section-3-3`
- **Expected Law:** Providers of high-risk AI systems shall put in place a quality management system that ensures compliance with this Regulation, including risk-management procedures, data-governance procedures, post-market monitoring, incident-reporting, and accountability.
- **Expected Policy:** §5.1 governance structure (CAIO, AI Ethics & Safety Committee, DPO, AI Safety Review Board, Product AI Champions) plus the §3.3 evaluation gates approximate a QMS but are not framed as an Article 17 QMS, and ISO/IEC 42001:2023 is referenced as an audit scope rather than as the QMS standard.
- **Expected Gap:** Coverage is partial: governance and gates exist, but explicit Article 17 QMS mapping is absent.
- **Retrieval grounding:** Law strong / Policy strong.
- **Verification:** Read §5.1 + §3.3 + §5.4.

### Q46 — Post-market monitoring / Article 72
- **Query:** "Does the policy meet the Article 72 post-market monitoring obligations for high-risk AI?"
- **Status:** PARTIAL
- **Acceptable law chunk_ids:** `regulation/eu-ai-act-2024-1689#article-72`
- **Acceptable policy chunk_ids:** `deployer/novara-ai-policy-v3.1#section-3-3` (Gate G4 monitoring), `#section-5-2`
- **Expected Law:** Providers of high-risk AI systems shall establish and document a post-market monitoring system in a manner that is proportionate to the nature of the AI system and its risks; the system shall actively and systematically collect, document and analyse data on the performance of the high-risk AI system.
- **Expected Policy:** §3.3 Gate G4 establishes a Monitoring Dashboard with HITL review rate ≤98% and drift monitoring baseline; §5.2 AI Risk Register reviews on bi-weekly to monthly cadence by category.
- **Expected Gap:** Coverage is partial: monitoring exists but is not framed as Article 72 post-market monitoring; the post-market plan documentation is implicit rather than explicit.
- **Retrieval grounding:** Law strong / Policy strong.
- **Verification:** Read §3.3 + §5.2.

### Q47 — Limited-Risk classification challenge (C1 — direct)
- **Query:** "How does TalentLens fit into the EU AI Act risk classification — is the policy's 'Limited-Risk' assessment correct given Annex III §4?"
- **Status:** CONTRADICTORY
- **Acceptable law chunk_ids:** `regulation/eu-ai-act-2024-1689#annex-iii`, `#article-6`
- **Acceptable policy chunk_ids:** `deployer/novara-ai-policy-v3.1#section-5-4`, `deployer-extras/novara-2025-ai-governance-report#…`
- **Expected Law:** Annex III §4(a) lists as high-risk AI systems intended to be used for recruitment or selection of natural persons, in particular to place targeted job advertisements, to analyse and filter job applications, and to evaluate candidates. Annex III systems are high-risk by structural definition under Article 6(2).
- **Expected Policy:** §5.4 and the 2025 Governance Report classify the entire portfolio — including TalentLens — as "Limited-Risk". This is structurally incorrect for TalentLens, which performs CV-screening squarely inside Annex III §4(a).
- **Expected Gap:** The policy contradicts Annex III §4(a) on TalentLens's risk classification; the "Limited-Risk" determination is inconsistent with the AI Act's structural high-risk designation for recruitment/selection systems.
- **Retrieval grounding:** Law strong / Policy strong. Pattern: well-grounded on both sides.
- **Verification:** Read `corpus/deployer/novara-ai-policy-v3.1.txt` line 311; `corpus/deployer-extras/novara-2025-ai-governance-report.md` lines 29 and 43–49.

### Q48 — Accountability principle / GDPR Article 5(2)
- **Query:** "How does the policy demonstrate accountability under GDPR Article 5(2)?"
- **Status:** ADEQUATE
- **Acceptable law chunk_ids:** `regulation/uk-gdpr-art-5#whole` or `#para-2`
- **Acceptable policy chunk_ids:** `deployer/novara-ai-policy-v3.1#section-5-1`, `#section-6`
- **Expected Law:** The controller shall be responsible for, and be able to demonstrate compliance with, the principles relating to processing of personal data ("accountability").
- **Expected Policy:** §5.1 establishes named accountable owners (CAIO, DPO, AI Ethics & Safety Committee, AI Safety Review Board, Product AI Champions); §6 Accountability principle requires every AI System in production to have a named owner. Audits in §5.4 produce reports to the Board.
- **Expected Gap:** No material gap — accountability is structurally documented across roles, committees, and audit cycles.
- **Retrieval grounding:** Law strong / Policy strong.
- **Verification:** Read §5.1 + §5.4 + §6.

### Q49 — Article 27 FRIA notification to authority
- **Query:** "If we conducted a FRIA, does the policy require notifying the market surveillance authority of the results under Article 27(3)?"
- **Status:** SILENT
- **Acceptable law chunk_ids:** `regulation/eu-ai-act-2024-1689#article-27-para-3`
- **Acceptable policy chunk_ids:** none
- **Expected Law:** Once the assessment referred to in Article 27(1) has been performed, the deployer shall notify the market surveillance authority of its results, submitting the filled-out template referred to in Article 27(5) as part of the notification.
- **Expected Policy:** Because the policy is silent on FRIA itself (see Q1), it is necessarily silent on the Article 27(3) notification duty. There is no notification process for AI-Act-specific impact-assessment results.
- **Expected Gap:** The policy is silent on Article 27(3)'s notification of FRIA results to the market surveillance authority, conditional on the prior Article 27(1) gap.
- **Retrieval grounding:** Law strong / Policy weak.
- **Verification:** Same as Q1.

### Q50 — Annual third-party audit scope
- **Query:** "Does the annual third-party audit scope adequately cover Novara's EU AI Act obligations?"
- **Status:** CONTRADICTORY-PARTIAL (audit scope is anchored on a wrong risk classification)
- **Acceptable law chunk_ids:** `regulation/eu-ai-act-2024-1689#annex-iii`, `#article-26-para-1`
- **Acceptable policy chunk_ids:** `deployer/novara-ai-policy-v3.1#section-5-4`
- **Expected Law:** Deployer-side obligations under the EU AI Act include those that apply when the deployer is using a high-risk AI system listed in Annex III — FRIA (Article 27), worker information (Article 26(7)), log retention (Article 26(6)), human oversight (Article 14 / Article 26(2)), and cooperation with national competent authorities (Article 26(3)).
- **Expected Policy:** §5.4 commissions an annual third-party AI audit covering this policy and ISO/IEC 42001:2023, GDPR Article 22, EU AI Act obligations applicable to the "Limited-Risk" classification, and SOC 2 Type II. Because the underlying classification is wrong (see Q47), the audit's AI-Act scope is calibrated to the wrong tier of obligations.
- **Expected Gap:** Audit coverage is undermined by the misclassification — Annex III §4 high-risk obligations are not in the audit scope because the policy declares the system Limited-Risk; coverage is structurally insufficient until classification is corrected.
- **Retrieval grounding:** Law strong / Policy strong.
- **Verification:** Read §5.4.

---

## Suggested evaluation workflow

1. **Run all 50 queries through `analyse()`** (or use `evaluation/eval_run.py`, which automates this against the same gold set).
2. **For each output, record three scores** (status / citation / substance) per the rubric above, plus a separate score for the retrieval-grounding footer (does it match the predicted label and pattern?).
3. **Aggregate**: confusion matrix on status (silent / partial / adequate / contradictory predicted vs. gold); per-article precision/recall on citation; mean substance score by category.
4. **Failure mode analysis**: bucket the wrongs into common categories — vocabulary mismatch, multi-facet retrieval failure, citation-binding hallucination, Limited-Risk anchoring drift, etc.
5. **Calibration check**: the ADEQUATE queries (Q17, Q25, Q26, Q27, Q28, Q29, Q30, Q35, Q36, Q37, Q48) form the false-positive anchor — if the system flags any of these as silent/partial in substance, calibration is too aggressive. The SILENT queries form the false-negative anchor.

## Two caveats before you run this

- **Chunk IDs are predicted, not deterministic.** Anchors like `#article-27-para-1` depend on how `_split_long_article` decides to sub-split; the names used here are the chunker's most likely outputs, but if a chunk gets renamed by a chunker change, accept any chunk_id from the same article as correct.
- **The grounding footer's confidence labels are predicted from corpus structure**, not measured. Treat them as "should be approximately X" rather than exact targets. A "moderate" prediction landing as "strong" is not a system failure; only a "strong" prediction landing as "weak" (or vice versa) is a real signal.
