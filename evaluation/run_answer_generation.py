
import json
import time
import sys
from pathlib import Path


PROJECT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_DIR))

from groq import RateLimitError
from src.qa_pipeline import generate_answer


# =========================================================
# 1. PATHS
# =========================================================

PROJECT_DIR = Path(__file__).resolve().parents[1]

INPUT_PATH = PROJECT_DIR / "evaluation" / "dataset" / "answer_eval_dataset.json"
OUTPUT_PATH = PROJECT_DIR / "evaluation" / "answer_generation_results.json"


# =========================================================
# 2. LOAD AND SAVE
# =========================================================

def load_json(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def save_results(results):
    with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=4, ensure_ascii=False)


# =========================================================
# 3. GENERATE WITH RETRIES
# =========================================================

def generate_with_retry(question):

    max_retries = 3

    for attempt in range(max_retries + 1):

        try:
            return generate_answer(question)

        except RateLimitError:

            if attempt == max_retries:
                raise

            wait_time = 30 * (attempt + 1)

            print(
                f"\nRate limit reached. "
                f"Retrying in {wait_time} seconds..."
            )

            time.sleep(wait_time)


# =========================================================
# 4. RUN EVALUATION
# =========================================================

def run_evaluation():

    dataset = load_json(INPUT_PATH)

    # Resume from existing results
    if OUTPUT_PATH.exists():
        all_results = load_json(OUTPUT_PATH)
    else:
        all_results = []

    completed_ids = {
        item["id"] for item in all_results
    }

    remaining = [
        item for item in dataset
        if item["id"] not in completed_ids
    ]

    print("=" * 70)
    print("ANSWER GENERATION EVALUATION")
    print("=" * 70)

    print(f"Total questions: {len(dataset)}")
    print(f"Already completed: {len(completed_ids)}")
    print(f"Remaining: {len(remaining)}")

    for item in remaining:

        question_id = item["id"]
        question = item["question"]

        print("\n" + "=" * 70)
        print(f"Processing {question_id}")
        print("=" * 70)

        print(f"Question: {question}")

        answer, retrieved_chunks = generate_with_retry(question)

        result = {
            **item,
            "generated_answer": answer,
            "retrieved_chunks": retrieved_chunks
        }

        all_results.append(result)

        # Save checkpoint
        save_results(all_results)

        print("\nGenerated answer:")
        print(answer)

        print(f"\nRetrieved chunks: {len(retrieved_chunks)}")
        print(f"Saved {question_id}")

        # Allow token usage to recover before next request
        if question_id != remaining[-1]["id"]:
            print("\nWaiting 30 seconds before next request...")
            time.sleep(30)

    print("\n" + "=" * 70)
    print("EVALUATION COMPLETED")
    print("=" * 70)

    print(f"Total completed: {len(all_results)}")
    print(f"Results saved to: {OUTPUT_PATH}")


if __name__ == "__main__":
    run_evaluation()
