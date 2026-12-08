
import json
from pathlib import Path


# =========================================================
# 1. PATHS
# =========================================================

PROJECT_DIR = Path(__file__).resolve().parents[1]

DATASET_DIR = PROJECT_DIR / "evaluation" / "dataset"

BATCH_FILES = [
    DATASET_DIR / "batch_1.json",
    DATASET_DIR / "batch_2.json",
]

OUTPUT_PATH = DATASET_DIR / "answer_eval_dataset.json"


# =========================================================
# 2. LOAD JSON
# =========================================================

def load_json(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


# =========================================================
# 3. NORMALIZE QUESTIONS
# =========================================================

def normalize_question(question, batch_name):

    # Batch 1 format
    if "reference_answer" in question:

        reference_answer = question["reference_answer"]

        expected_sources = question.get(
            "expected_sources", []
        )

        relevant_chunks = []

        category = question.get("category", "unknown")

    # Batch 2 format
    elif "ground_truth" in question:

        ground_truth = question["ground_truth"]

        reference_answer = ground_truth["answer"]

        expected_sources = [{
            "document": ground_truth["source"],
            "pages": [ground_truth["page"]]
        }]

        relevant_chunks = ground_truth.get(
            "relevant_chunks", []
        )

        category = question.get(
            "type", "unknown"
        )

    else:
        raise ValueError(
            f"Unknown dataset format for {question.get('id')}"
        )

    return {
        "id": question["id"],
        "batch": batch_name,
        "category": category,
        "question": question["question"],
        "reference_answer": reference_answer,
        "expected_sources": expected_sources,
        "relevant_chunks": relevant_chunks,
    }


# =========================================================
# 4. PREPARE UNIFIED DATASET
# =========================================================

def prepare_dataset():

    unified_dataset = []

    for batch_path in BATCH_FILES:

        if not batch_path.exists():
            raise FileNotFoundError(
                f"Dataset not found: {batch_path}"
            )

        batch_name = batch_path.stem

        dataset = load_json(batch_path)

        if isinstance(dataset, dict):
            dataset = dataset["questions"]

        print(f"\nProcessing {batch_name}...")

        for question in dataset:

            normalized = normalize_question(
                question,
                batch_name
            )

            unified_dataset.append(normalized)

            print(
                f"  Added {normalized['id']}"
            )

    # Sort by question number
    unified_dataset.sort(
        key=lambda item: int(item["id"][1:])
    )

    # Check duplicate question IDs
    question_ids = [
        item["id"] for item in unified_dataset
    ]

    if len(question_ids) != len(set(question_ids)):
        raise ValueError(
            "Duplicate question IDs found."
        )

    # Save unified dataset
    with open(
        OUTPUT_PATH,
        "w",
        encoding="utf-8"
    ) as f:

        json.dump(
            unified_dataset,
            f,
            indent=4,
            ensure_ascii=False
        )

    print("\n" + "=" * 65)
    print("ANSWER EVALUATION DATASET PREPARED")
    print("=" * 65)

    print(f"Total questions: {len(unified_dataset)}")
    print(f"Batch 1 questions: {sum(q['batch'] == 'batch_1' for q in unified_dataset)}")
    print(f"Batch 2 questions: {sum(q['batch'] == 'batch_2' for q in unified_dataset)}")
    print(f"Output: {OUTPUT_PATH}")


# =========================================================
# 5. RUN
# =========================================================

if __name__ == "__main__":
    prepare_dataset()
