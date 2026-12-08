
import json
import sys
from pathlib import Path
from collections import defaultdict

PROJECT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_DIR))

from src.retrieval.comparison_retriever import RetrievalComparison


# ============================================================
# CONFIGURATION
# ============================================================

EVALUATION_DIR = PROJECT_DIR / "evaluation"
DATA_DIR = PROJECT_DIR / "data" / "processed"

BATCH_FILES = {
    "batch_1": EVALUATION_DIR / "dataset" / "batch_1.json",
    "batch_2": EVALUATION_DIR / "dataset" / "batch_2.json"
}

BASELINE_CHUNKS_PATH = DATA_DIR / "chunks.json"
EXPERIMENTAL_CHUNKS_PATH = DATA_DIR / "structure_aware_chunks.json"

OUTPUT_PATH = EVALUATION_DIR / "chunking_comparison_results.json"

K_VALUES = [5, 10, 20]
MAX_K = max(K_VALUES)


# ============================================================
# DATA LOADING
# ============================================================

def load_json(path):
    with open(path, "r", encoding="utf-8") as file:
        return json.load(file)


def load_chunks(path):
    chunks = load_json(path)
    return chunks


def get_pages(chunk):
    pages = chunk.get("pages")

    if pages:
        return set(pages)

    page = chunk.get("page")
    return {page} if page is not None else set()


def normalize_source(source):
    return Path(source).name.lower().strip()


# ============================================================
# GROUND TRUTH CONVERSION
# ============================================================

def get_expected_evidence(question, batch_name, baseline_chunk_map):
    """
    Returns a set of (normalized_source, page_number) pairs.

    Batch 1:
        Uses manually annotated source/page evidence.

    Batch 2:
        Converts manually annotated baseline chunk IDs
        into source/page evidence.
    """

    evidence = set()

    if batch_name == "batch_1":

        expected_sources = question.get("expected_sources", [])

        for item in expected_sources:
            source = item["document"]
            pages = item["pages"]

            for page in pages:
                evidence.add((normalize_source(source), page))

    elif batch_name == "batch_2":

        relevant_ids = (
            question.get("ground_truth", {})
            .get("relevant_chunks", [])
        )

        for chunk_id in relevant_ids:

            if chunk_id not in baseline_chunk_map:
                raise ValueError(
                    f"Unknown baseline chunk ID: {chunk_id}"
                )

            chunk = baseline_chunk_map[chunk_id]
            source = normalize_source(chunk["source"])

            for page in get_pages(chunk):
                evidence.add((source, page))

    if not evidence:
        raise ValueError(
            f"No ground-truth evidence found for "
            f"{question.get('id', 'unknown question')}"
        )

    return evidence


# ============================================================
# RELEVANCE MAPPING
# ============================================================

def find_relevant_chunks(chunks, expected_evidence):
    """
    Maps source/page evidence to relevant chunks
    independently for each chunking strategy.
    """

    relevant_ids = set()

    for chunk in chunks:

        source = normalize_source(chunk["source"])
        pages = get_pages(chunk)

        for page in pages:
            if (source, page) in expected_evidence:
                relevant_ids.add(chunk["chunk_id"])
                break

    return relevant_ids


# ============================================================
# METRICS
# ============================================================

def calculate_metrics(results, relevant_ids, k_values):

    metrics = {}

    for k in k_values:

        top_results = results[:k]

        retrieved_ids = [
            result["chunk_id"]
            for result in top_results
        ]

        relevant_retrieved = [
            chunk_id
            for chunk_id in retrieved_ids
            if chunk_id in relevant_ids
        ]

        precision = len(relevant_retrieved) / k

        recall = (
            len(set(relevant_retrieved)) / len(relevant_ids)
            if relevant_ids else 0.0
        )

        reciprocal_rank = 0.0

        for rank, chunk_id in enumerate(retrieved_ids, start=1):
            if chunk_id in relevant_ids:
                reciprocal_rank = 1.0 / rank
                break

        hit_rate = 1.0 if relevant_retrieved else 0.0

        metrics[f"P@{k}"] = precision
        metrics[f"R@{k}"] = recall
        metrics[f"MRR@{k}"] = reciprocal_rank
        metrics[f"Hit@{k}"] = hit_rate

    return metrics


def calculate_average(question_results):

    if not question_results:
        return {}

    metric_names = question_results[0]["metrics"].keys()

    averages = {}

    for metric in metric_names:
        values = [
            result["metrics"][metric]
            for result in question_results
        ]

        averages[metric] = sum(values) / len(values)

    return averages


# ============================================================
# EVALUATION
# ============================================================

def evaluate_batch(
    questions,
    batch_name,
    comparison,
    baseline_chunks,
    experimental_chunks,
    baseline_chunk_map
):

    strategies = {
        "baseline": {
            "retriever": comparison.baseline,
            "chunks": baseline_chunks
        },
        "structure_aware": {
            "retriever": comparison.experimental,
            "chunks": experimental_chunks
        }
    }

    batch_results = {
        "question_count": len(questions),
        "strategies": {}
    }

    for strategy_name, config in strategies.items():

        print("\n" + "=" * 65)
        print(f"{batch_name.upper()} - {strategy_name.upper()}")
        print("=" * 65)

        retriever = config["retriever"]
        chunks = config["chunks"]

        question_results = []

        for question in questions:

            question_id = question["id"]
            query = question["question"]

            expected_evidence = get_expected_evidence(
                question,
                batch_name,
                baseline_chunk_map
            )

            relevant_ids = find_relevant_chunks(
                chunks,
                expected_evidence
            )

            if not relevant_ids:
                raise ValueError(
                    f"No relevant chunks mapped for "
                    f"{question_id} in {strategy_name}"
                )

            # Retrieve once at maximum K.
            retrieved_results = retriever.retrieve(
                query,
                top_k=MAX_K
            )

            metrics = calculate_metrics(
                retrieved_results,
                relevant_ids,
                K_VALUES
            )

            question_results.append({
                "id": question_id,
                "question": query,
                "expected_evidence_pages": len(expected_evidence),
                "relevant_chunk_count": len(relevant_ids),
                "retrieved": [
                    {
                        "rank": rank,
                        "chunk_id": result["chunk_id"],
                        "source": result["source"],
                        "page": result["page"],
                        "score": float(result["score"]),
                        "relevant": (
                            result["chunk_id"] in relevant_ids
                        )
                    }
                    for rank, result in enumerate(
                        retrieved_results[:MAX_K],
                        start=1
                    )
                ],
                "metrics": metrics
            })

            print(
                f"{question_id}: "
                + " | ".join(
                    f"{name}={value:.4f}"
                    for name, value in metrics.items()
                )
            )

        averages = calculate_average(question_results)

        batch_results["strategies"][strategy_name] = {
            "averages": averages,
            "questions": question_results
        }

        print("\nAggregate metrics:")

        for metric, value in averages.items():
            print(f"{metric}: {value:.4f}")

    return batch_results


# ============================================================
# MAIN
# ============================================================

def main():

    print("Loading chunk collections...")

    baseline_chunks = load_chunks(BASELINE_CHUNKS_PATH)
    experimental_chunks = load_chunks(EXPERIMENTAL_CHUNKS_PATH)

    baseline_chunk_map = {
        chunk["chunk_id"]: chunk
        for chunk in baseline_chunks
    }

    print(f"Baseline chunks: {len(baseline_chunks)}")
    print(f"Experimental chunks: {len(experimental_chunks)}")

    print("\nInitializing retrieval comparison...")

    comparison = RetrievalComparison(
        neighbor_threshold=0.50
    )

    final_results = {
        "configuration": {
            "k_values": K_VALUES,
            "neighbor_threshold": 0.50,
            "baseline_chunk_count": len(baseline_chunks),
            "experimental_chunk_count": len(experimental_chunks),
            "ground_truth_method": (
                "Batch 1 uses annotated source/pages. "
                "Batch 2 baseline relevant chunk IDs are "
                "converted to source/page evidence. "
                "Evidence is then mapped independently "
                "to each chunk collection."
            )
        },
        "batches": {}
    }

    for batch_name, batch_path in BATCH_FILES.items():

        print("\n" + "#" * 70)
        print(f"EVALUATING {batch_name.upper()}")
        print("#" * 70)

        questions = load_json(batch_path)

        batch_results = evaluate_batch(
            questions=questions,
            batch_name=batch_name,
            comparison=comparison,
            baseline_chunks=baseline_chunks,
            experimental_chunks=experimental_chunks,
            baseline_chunk_map=baseline_chunk_map
        )

        final_results["batches"][batch_name] = batch_results

    with open(OUTPUT_PATH, "w", encoding="utf-8") as file:
        json.dump(
            final_results,
            file,
            indent=4,
            ensure_ascii=False
        )

    print("\n" + "=" * 70)
    print("CHUNKING COMPARISON COMPLETED")
    print("=" * 70)

    print(f"Results saved to: {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
