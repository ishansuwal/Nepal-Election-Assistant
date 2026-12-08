
import json
from pathlib import Path
from collections import defaultdict


import sys
from pathlib import Path


PROJECT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_DIR))

from src.retrieval.retriever import retrieve


# =========================================================
# 1. CONFIGURATION
# =========================================================

PROJECT_DIR = Path(__file__).resolve().parents[1]

EVALUATION_DIR = PROJECT_DIR / "evaluation"
DATASET_DIR = EVALUATION_DIR / "dataset"

PROCESSED_DIR = PROJECT_DIR / "data" / "processed"


BATCH_NAME = "batch_1"

K_VALUES = [5, 10, 20]
MAX_K = max(K_VALUES)

DATASET_PATH = DATASET_DIR / f"{BATCH_NAME}.json"
CHUNKS_PATH = PROCESSED_DIR / "chunks.json"

OUTPUT_PATH = (
    EVALUATION_DIR /
    f"{BATCH_NAME}_retrieval_results.json"
)


# =========================================================
# 2. LOAD DATA
# =========================================================

def load_json(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


dataset = load_json(DATASET_PATH)
chunks = load_json(CHUNKS_PATH)

# Support either a direct list or a dictionary containing
# a "questions" list.
if isinstance(dataset, dict):
    dataset = dataset["questions"]

print("=" * 70)
print("RETRIEVAL EVALUATION")
print("=" * 70)

print(f"Dataset: {BATCH_NAME}")
print(f"Questions: {len(dataset)}")
print(f"Total chunks: {len(chunks)}")
print(f"K values: {K_VALUES}")


# =========================================================
# 3. PREPARE CHUNK LOOKUP
# =========================================================

chunk_lookup = {
    chunk["chunk_id"]: chunk
    for chunk in chunks
}


# =========================================================
# 4. GET RELEVANT CHUNKS
# =========================================================

def get_relevant_chunks(question):
    """
    Supports both dataset formats.

    Batch 1:
        expected_sources:
            - document
            - pages

        Relevance is determined by matching source and page.

    Batch 2:
        ground_truth:
            - relevant_chunks

        Relevance is determined by exact chunk IDs.
    """

    relevant_ids = set()

    # ---------------------------------------------
    # Batch 1: Page-level relevance
    # ---------------------------------------------

    if "expected_sources" in question:

        for expected_source in question["expected_sources"]:

            expected_document = expected_source["document"]
            expected_pages = expected_source["pages"]

            if not isinstance(expected_pages, list):
                expected_pages = [expected_pages]

            expected_pages = {
                int(page) for page in expected_pages
            }

            for chunk in chunks:

                if (
                    chunk["source"] == expected_document
                    and int(chunk["page"]) in expected_pages
                ):
                    relevant_ids.add(chunk["chunk_id"])

    # ---------------------------------------------
    # Batch 2: Exact chunk-level relevance
    # ---------------------------------------------

    elif "ground_truth" in question:

        relevant_ids = set(
            question["ground_truth"]["relevant_chunks"]
        )

    else:
        raise ValueError(
            f"Unknown ground-truth format: {question.get('id')}"
        )

    return relevant_ids


# =========================================================
# 5. INITIALIZE METRIC STORAGE
# =========================================================

metrics = {
    k: {
        "precision": [],
        "recall": [],
        "mrr": [],
        "hit_rate": [],
    }
    for k in K_VALUES
}

question_results = []


# =========================================================
# 6. EVALUATE QUESTIONS
# =========================================================

for question in dataset:

    question_id = question["id"]
    question_text = question["question"]

    relevant_ids = get_relevant_chunks(question)

    if not relevant_ids:
        raise ValueError(
            f"No relevant chunks found for {question_id}"
        )

    # Retrieve once using the maximum K.
    results = retrieve(
        question_text,
        top_k=MAX_K
    )

    retrieved_ids = [
        result["chunk_id"]
        for result in results
    ]

    print("\n" + "=" * 70)
    print(f"{question_id}: {question_text}")
    print("=" * 70)

    print(f"Relevant chunks: {sorted(relevant_ids)}")
    print(f"Retrieved chunks: {retrieved_ids}")

    per_question_metrics = {}

    # ---------------------------------------------
    # Calculate metrics at each K
    # ---------------------------------------------

    for k in K_VALUES:

        top_k_ids = retrieved_ids[:k]

        relevant_retrieved = [
            chunk_id
            for chunk_id in top_k_ids
            if chunk_id in relevant_ids
        ]

        # Precision@K
        precision = len(relevant_retrieved) / k

        # Recall@K
        recall = (
            len(relevant_retrieved) / len(relevant_ids)
        )

        # MRR@K
        reciprocal_rank = 0

        for rank, chunk_id in enumerate(
            top_k_ids,
            start=1
        ):
            if chunk_id in relevant_ids:
                reciprocal_rank = 1 / rank
                break

        # Hit Rate@K
        hit_rate = int(len(relevant_retrieved) > 0)

        # Store individual question metrics
        metrics[k]["precision"].append(precision)
        metrics[k]["recall"].append(recall)
        metrics[k]["mrr"].append(reciprocal_rank)
        metrics[k]["hit_rate"].append(hit_rate)

        per_question_metrics[f"k_{k}"] = {
            "precision": round(precision, 4),
            "recall": round(recall, 4),
            "mrr": round(reciprocal_rank, 4),
            "hit_rate": hit_rate,
            "relevant_retrieved": relevant_retrieved,
            "retrieved_chunks": top_k_ids,
        }

        print(
            f"\nK={k} | "
            f"Precision: {precision:.4f} | "
            f"Recall: {recall:.4f} | "
            f"MRR: {reciprocal_rank:.4f} | "
            f"Hit Rate: {hit_rate}"
        )

    # Store question-level results
    question_results.append({
        "id": question_id,
        "question": question_text,
        "relevant_chunks": sorted(relevant_ids),
        "retrieved_chunks": retrieved_ids,
        "metrics": per_question_metrics,
    })


# =========================================================
# 7. CALCULATE OVERALL METRICS
# =========================================================

overall_results = {}

print("\n\n")
print("=" * 70)
print("OVERALL RETRIEVAL RESULTS")
print("=" * 70)

for k in K_VALUES:

    overall = {}

    for metric_name, values in metrics[k].items():

        average = (
            sum(values) / len(values)
            if values else 0
        )

        overall[metric_name] = round(average, 4)

    overall_results[f"k_{k}"] = overall

    print(f"\nK = {k}")

    print(f"Precision@{k}: {overall['precision']:.4f}")
    print(f"Recall@{k}:    {overall['recall']:.4f}")
    print(f"MRR@{k}:       {overall['mrr']:.4f}")
    print(f"Hit Rate@{k}:  {overall['hit_rate']:.4f}")


# =========================================================
# 8. SAVE RESULTS
# =========================================================

output = {
    "batch": BATCH_NAME,
    "total_questions": len(dataset),
    "k_values": K_VALUES,
    "overall_metrics": overall_results,
    "question_results": question_results,
}

with open(
    OUTPUT_PATH,
    "w",
    encoding="utf-8"
) as f:

    json.dump(
        output,
        f,
        indent=4,
        ensure_ascii=False
    )

print("\n" + "=" * 70)
print("EVALUATION COMPLETED")
print("=" * 70)

print(f"Results saved to: {OUTPUT_PATH}")
