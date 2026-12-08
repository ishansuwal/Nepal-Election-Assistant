# Evaluation and Experiments

This directory contains the evaluation datasets, scripts, and results used to assess the Nepal Election RAG system.

## 1. Evaluation Objectives

The evaluation focuses on two aspects:

1. **Retrieval quality:** How effectively does the system retrieve relevant document passages?
2. **Answer generation quality:** How accurate, faithful, relevant, and properly cited are the generated answers?

A comparison is also conducted between fixed-size chunking and hybrid structure-aware chunking.

## 2. Retrieval Evaluation

### Dataset

The retrieval evaluation contains 20 manually prepared questions divided into two batches:

- Batch 1: Q01–Q10
- Batch 2: Q11–Q20

The questions cover constitutional provisions, the Election Commission, electoral systems, proportional representation, and election procedures.

### Metrics

| Metric | Description |
|---|---|
| Precision@K | Proportion of retrieved chunks considered relevant |
| Recall@K | Proportion of relevant chunks retrieved |
| MRR@K | Reciprocal rank of the first relevant retrieved chunk |
| Hit Rate@K | Proportion of questions with at least one relevant result |

### Results

The following table presents the combined averages across both batches.

| Metric | K | Fixed-size | Hybrid |
|---|---:|---:|---:|
| Precision | 5 | 0.140 | 0.180 |
| Recall | 5 | 0.650 | 0.733 |
| MRR | 5 | 0.525 | 0.543 |
| Hit Rate | 5 | 0.650 | 0.750 |
| Precision | 10 | 0.090 | 0.105 |
| Recall | 10 | 0.850 | 0.846 |
| MRR | 10 | 0.553 | 0.563 |
| Hit Rate | 10 | 0.850 | 0.900 |
| Precision | 20 | 0.048 | 0.055 |
| Recall | 20 | 0.875 | 0.863 |
| MRR | 20 | 0.556 | 0.563 |
| Hit Rate | 20 | 0.900 | 0.900 |

### Observations

- Hybrid chunking improves Precision@K across the evaluated K values.
- MRR shows modest improvements.
- Hit Rate improves at K=5 and K=10.
- Recall improves at K=5 but is slightly lower at K=10 and K=20.
- The results suggest that structure-aware chunking can improve retrieval quality in some cases, but does not consistently outperform fixed-size chunking on every metric.

## 3. Answer Generation Evaluation

Twenty generated answers were evaluated using four criteria:

- Correctness
- Faithfulness
- Answer relevancy
- Citation accuracy

Each criterion was scored on a scale of 1 to 5.

### Automated Evaluation

| Criterion | Average Score |
|---|---:|
| Correctness | 4.80 |
| Faithfulness | 4.95 |
| Answer relevancy | 4.80 |
| Citation accuracy | 5.00 |
| Overall | 4.8875 / 5 |

### Manual Review

Five selected answers (Q02, Q04, Q08, Q11, and Q16) were manually reviewed.

The manual review identified issues including:

- Unsupported generalization beyond the retrieved context.
- Differences between a question's intended constitutional meaning and the information available in the retrieved FAQ.
- Some citation inaccuracies or insufficiently supported references.

After applying manual corrections to these five questions, the adjusted averages were:

| Criterion | Adjusted Average |
|---|---:|
| Correctness | 4.65 |
| Faithfulness | 4.80 |
| Answer relevancy | 4.65 |
| Citation accuracy | 4.85 |
| Overall | 4.7375 / 5 |

**Note:** The adjusted scores are based on manual corrections to five selected answers, not a complete independent manual evaluation of all twenty answers.

## 4. Experimental Design

### Baseline

- Fixed-size chunking for all four documents.
- 500-token chunk size.
- 100-token overlap.
- 462 chunks.
- `all-MiniLM-L6-v2` embeddings.
- FAISS inner-product index with normalized embeddings.

### Hybrid Experiment

- Article- and clause-aware chunking for the Constitution of Nepal.
- Fixed-size chunking for the other three documents.
- 606 chunks.
- Same embedding model and similarity-search approach.
- Separate experimental FAISS index.

The original baseline artifacts were preserved to support comparison.

## 5. Evaluation Limitations

- The evaluation dataset contains only 20 questions and may not represent the full range of real user queries.
- Relevance was mapped using document and page overlap, which does not guarantee that every overlapping chunk contains directly relevant information.
- The two chunking strategies produce different numbers and sizes of chunks, affecting chunk-level precision and recall.
- Batch 2 originally used baseline chunk IDs, which were mapped to document and page evidence for the experimental comparison.
- LLM-based evaluation may not perfectly reflect human judgments.
- Manual review covered only five selected answers.

Therefore, the results should be interpreted as an initial comparative experiment rather than definitive evidence of general retrieval superiority.

## 6. Main Scripts

| File | Purpose |
|---|---|
| `retrieval_eval.py` | Evaluates baseline retrieval |
| `compare_chunking_retrieval.py` | Compares baseline and hybrid retrieval |
| `prepare_answer_eval.py` | Prepares answer evaluation data |
| `run_answer_generation.py` | Generates answers for evaluation |
| `evaluate_answers.py` | Evaluates generated answers |
| `observations.md` | Records experiment observations |

## 7. Results Files

The directory also contains evaluation datasets and generated result files, including:

- `chunking_comparison_results.json`
- `manual_audit_results.json`
- `batch_1_retrieval_results.json`
- Answer-generation evaluation results

These files provide the detailed per-question results behind the summary tables in this document.