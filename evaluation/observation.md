
# Evaluation — Observations

# Part 1: Retrieval Evaluation

## Observation 1: Fixed-size chunking and legal document structure

**Issue:** Some retrieved chunks contain multiple legal provisions or unrelated content because fixed-size chunking does not respect article boundaries.

**Example:** `chunk_00218` (Constitution of Nepal, page 134) contains:
- Article 245(6)–(8): Eligibility, remuneration, and service restrictions of Election Commissioners.
- Article 246(1): Election Commission's election-related responsibilities.
- Article 246(2): Holding referendums on matters of national importance.

**Similarity test:**

| Chunk | Content | Cosine similarity |
|---|---|---:|
| `chunk_00218` | Article 245(6)–(8) + Article 246(1)–(2) | 0.5367 |
| `chunk_00219` | Article 246(3)–(5) and subsequent provisions | 0.7955 |

**Finding:** Mixing provisions from different articles can dilute semantic representations and reduce retrieval relevance.

**Proposed experiment:** Compare the current fixed-size chunking baseline (500 tokens, 100 overlap) against structure-aware chunking that preserves article and clause boundaries.

**Current decision:** Do not modify the baseline pipeline during the initial evaluation.

## Observation 2: Query Wording Sensitivity

Diagnostic experiments were conducted for Q11 (Election Commission composition) and Q16 (Proportional Representation).

Using the original questions, both relevant chunks ranked 23rd in FAISS-only retrieval.

Alternative query formulations improved retrieval:

- Q11: The relevant chunk improved from rank 23 to rank 1.
- Q16: The relevant chunk improved from rank 23 to rank 1.

For Q11, the best alternative query achieved rank 1 despite having a lower similarity score than the original query. This demonstrates that ranking depends on relative similarity across the document collection.

Neighbor expansion did not recover Q11's target within the top 20. For Q16, neighbor expansion recovered the target at rank 22.

**Interpretation:** The current embedding retrieval system is sensitive to query formulation. Query-document vocabulary alignment may be contributing to retrieval failures.

**Decision:** Keep original benchmark questions unchanged. Preserve the current retrieval configuration as the baseline. Investigate query expansion or hybrid retrieval as separate experiments.

# Part 2: Answer Generation Evaluation

## Observation 3: Overall answer quality

The answer-generation pipeline was evaluated using 20 questions across four dimensions:

- Correctness
- Faithfulness
- Answer relevancy
- Citation accuracy

LLM-as-a-judge evaluation was performed first, followed by manual auditing of five selected questions: Q02, Q04, Q08, Q11 and Q16.

**Final adjusted results:**

| Metric | Adjusted score |
|---|---:|
| Correctness | 4.65 / 5 |
| Faithfulness | 4.80 / 5 |
| Answer relevancy | 4.65 / 5 |
| Citation accuracy | 4.85 / 5 |
| Overall | 4.74 / 5 |

**Finding:** The system generally generates correct, relevant and well-cited answers. However, the automated evaluation alone does not identify every answer-quality issue, making manual auditing important.

## Observation 4: Retrieval failures affect answer generation

**Example: Q09**

The system could not retrieve the necessary constitutional provisions for Article 246(2)–(5).

Instead of generating an unsupported answer, it acknowledged that the provided context was insufficient.

**Finding:** The abstention behavior was appropriate, but the final answer was still unsuccessful because retrieval failed to supply the required information.

**Implication:** Answer-generation quality cannot be evaluated independently of retrieval quality. Retrieval failures directly affect the system's ability to answer questions.

## Observation 5: Unsupported expansion and constitutional accuracy

Manual auditing identified several issues:

- **Q02:** The answer generalized the mixed electoral system to provincial and local levels without sufficient support in the retrieved context.
- **Q04:** The answer included some interpretive expansion beyond the retrieved passages.
- **Q11:** The answer used current Election Commission information from the FAQ but did not fully address the constitutional composition and leadership structure requested.
- **Q16:** The core explanation of proportional representation was correct, and the 50% women representation claim was supported by retrieved context. However, the reference to Article 86(2) and (3) was inaccurate and inadequately supported.

**Finding:** Even when the retrieved context is relevant, the generator may introduce unsupported generalizations, interpretive expansions or inaccurate constitutional references.

**Proposed improvement:** Strengthen generation instructions to distinguish explicitly supported facts from additional interpretation and require precise constitutional article references.

## Observation 6: Citation grounding

The manually audited answers demonstrated that citation quality should be checked against the actual retrieved context, not merely against whether the cited document exists.

Q08 was initially flagged during manual review, but subsequent inspection confirmed that the relevant constitutional chunk was retrieved and the citation was supported.

Q16 demonstrated a different problem: an inaccurate constitutional article reference despite otherwise relevant retrieved material.

**Finding:** Citation evaluation should verify:
1. Whether the cited source was retrieved.
2. Whether the cited page contains the relevant information.
3. Whether the cited passage supports the specific claim.
4. Whether constitutional article and clause references are accurate.

# Part 3: Baseline and Experimental Decisions

## Current baseline configuration

| Component | Configuration |
|---|---|
| Chunking | Fixed-size |
| Chunk size | 500 tokens |
| Chunk overlap | 100 tokens |
| Embedding model | all-MiniLM-L6-v2 |
| Embedding dimensions | 384 |
| Vector database | FAISS |
| Similarity | Cosine similarity |
| Retrieval top-K | 5 |
| Neighbor threshold | 0.50 |
| Generation model | openai/gpt-oss-20b |

## Baseline evaluation summary

| Evaluation | Dataset size |
|---|---:|
| Retrieval evaluation | 20 questions |
| Answer-generation evaluation | 20 questions |
| Manual answer audit | 5 questions |

**Adjusted answer-generation baseline:** 4.74 / 5 (94.75%).

**Decision:** Preserve the current pipeline, configuration, benchmark questions and original evaluation results. Use this baseline to compare future experiments.

## Proposed improvement experiments

1. Structure-aware chunking for constitutional and legal documents.
2. Query expansion or hybrid retrieval to address query wording sensitivity.
3. Improved context selection to reduce irrelevant or redundant chunks.
4. Generation prompt improvements for factual completeness and citation grounding.

Each experiment should be evaluated independently against the same benchmark before adopting changes to the pipeline.
