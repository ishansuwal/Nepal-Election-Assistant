
import json
import os
import re
import time
from pathlib import Path

from dotenv import load_dotenv
from groq import Groq, RateLimitError


# ============================================================
# CONFIGURATION
# ============================================================

PROJECT_DIR = Path(__file__).resolve().parents[1]

INPUT_FILE = PROJECT_DIR / "evaluation" / "answer_generation_results.json"
OUTPUT_FILE = PROJECT_DIR / "evaluation" / "answer_evaluation_results.json"
SUMMARY_FILE = PROJECT_DIR / "evaluation" / "answer_evaluation_summary.json"

MODEL_NAME = "openai/gpt-oss-20b"

MAX_CONTEXT_CHARS = 12000
MAX_ANSWER_CHARS = 4500

REQUEST_DELAY = 40
MAX_RETRIES = 3


# ============================================================
# INITIALIZATION
# ============================================================

load_dotenv(PROJECT_DIR / ".env")

api_key = os.getenv("GROQ_API_KEY")

if not api_key:
    raise ValueError("GROQ_API_KEY not found in .env")

client = Groq(api_key=api_key)


# ============================================================
# CONTEXT FORMATTING
# ============================================================

def format_context(chunks):
    """Format retrieved chunks while keeping the prompt manageable."""

    formatted = []
    total_chars = 0
    was_truncated = False

    for chunk in chunks:
        chunk_text = chunk.get("text", "")

        remaining = MAX_CONTEXT_CHARS - total_chars

        if remaining <= 0:
            was_truncated = True
            break

        if len(chunk_text) > remaining:
            chunk_text = chunk_text[:remaining]
            was_truncated = True

        entry = (
            f"Source: {chunk.get('source')}\n"
            f"Page: {chunk.get('page')}\n"
            f"Chunk ID: {chunk.get('chunk_id')}\n"
            f"Content:\n{chunk_text}\n"
        )

        formatted.append(entry)
        total_chars += len(entry)

        if was_truncated:
            break

    result = "\n---\n".join(formatted)

    if was_truncated:
        result += "\n[NOTE: Retrieved context was truncated for evaluation.]"

    return result


# ============================================================
# EVALUATION PROMPT
# ============================================================

def build_evaluation_prompt(record):

    context = format_context(record.get("retrieved_chunks", []))

    answer = record.get("generated_answer", "")
    answer = answer[:MAX_ANSWER_CHARS]

    if len(record.get("generated_answer", "")) > MAX_ANSWER_CHARS:
        answer += "\n[ANSWER TRUNCATED FOR EVALUATION]"

    return f"""
You are an evaluator assessing a Retrieval-Augmented Generation (RAG)
system about Nepal's electoral system.

Evaluate the generated answer using ONLY the information provided below.

QUESTION:
{record['question']}

REFERENCE ANSWER:
{record['reference_answer']}

RETRIEVED CONTEXT:
{context}

GENERATED ANSWER:
{answer}


EVALUATION DIMENSIONS:

1. CORRECTNESS (1-5)
Does the answer accurately address the question?
Does it cover the important information in the reference answer?

2. FAITHFULNESS (1-5)
Are the factual claims in the generated answer supported by the
retrieved context?

Penalize unsupported claims, even if they might be factually correct
in the real world.

3. ANSWER RELEVANCY (1-5)
Does the answer directly address the question?
Penalize irrelevant details, unnecessary expansion, and content
that does not help answer the question.

4. CITATION ACCURACY (1-5)
Check whether cited source filenames and page numbers actually
appear in the retrieved context.

Also check whether the cited context supports the claims associated
with those citations.

A citation to a correct document/page that was NOT retrieved should
not receive full credit for grounding.

SCORING SCALE:

5 = Excellent
4 = Good, with minor issues
3 = Partially satisfactory, with noticeable issues
2 = Poor, with major issues
1 = Very poor or completely incorrect

IMPORTANT:
- Do not reward an answer merely for being long.
- Do not assume unsupported claims are correct.
- Do not penalize an answer for using different wording from the reference.
- An answer may be correct but unfaithful if its claims are not supported
  by the retrieved context.
- If retrieval failed and the model appropriately abstained, evaluate
  correctness and faithfulness in light of the question and reference.
- Be strict but fair.

Return ONLY valid JSON using this exact structure:

{{
    "correctness": {{
        "score": 1,
        "reason": "Explanation"
    }},
    "faithfulness": {{
        "score": 1,
        "reason": "Explanation"
    }},
    "answer_relevancy": {{
        "score": 1,
        "reason": "Explanation"
    }},
    "citation_accuracy": {{
        "score": 1,
        "reason": "Explanation"
    }},
    "unsupported_claims": [
        "Claim not supported by retrieved context"
    ],
    "citation_issues": [
        "Incorrect or unsupported citation"
    ],
    "overall_observation": "Brief evaluation of this answer"
}}
"""


# ============================================================
# JSON PARSING
# ============================================================

def parse_json_response(response_text):

    response_text = response_text.strip()

    # Handle possible Markdown code fences.
    response_text = re.sub(
        r"^```(?:json)?\s*|\s*```$",
        "",
        response_text,
        flags=re.IGNORECASE
    )

    try:
        return json.loads(response_text)
    except json.JSONDecodeError:
        pass

    # Fallback: extract the outermost JSON object.
    start = response_text.find("{")
    end = response_text.rfind("}")

    if start == -1 or end == -1:
        raise ValueError("No JSON object found in judge response")

    return json.loads(response_text[start:end + 1])


# ============================================================
# LLM JUDGE
# ============================================================




def evaluate_with_retry(record):

    prompt = build_evaluation_prompt(record)

    for attempt in range(1, MAX_RETRIES + 1):

        response_text = None

        try:
            response = client.chat.completions.create(
                model=MODEL_NAME,
                messages=[
                    {
                        "role": "system",
                        "content": (
                            "You are a strict and objective RAG evaluation judge. "
                            "Return exactly one complete JSON object. "
                            "Include all seven required top-level fields: "
                            "correctness, faithfulness, answer_relevancy, "
                            "citation_accuracy, unsupported_claims, "
                            "citation_issues, and overall_observation. "
                            "Never omit any field. "
                            "Do not use Markdown fences or additional text."
                        )
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=0,
                max_tokens=6000
            )

            message = response.choices[0].message

            print("\nDEBUG RESPONSE:")
            print("Finish reason:", response.choices[0].finish_reason)
            print("Message:", message.model_dump())

            response_text = message.content

            if not response_text:
                finish_reason = response.choices[0].finish_reason

                raise ValueError(
                    f"Model returned no content. Finish reason: {finish_reason}"
                )

            # Parse the returned JSON.
            evaluation = parse_json_response(response_text)

            # Validate all required fields and scores.
            validate_evaluation(evaluation)

            return evaluation

        except RateLimitError:
            wait_time = 40 * attempt

            print(
                f"Rate limit reached. "
                f"Retrying in {wait_time} seconds..."
            )

            time.sleep(wait_time)

        except Exception as e:

            print(f"\nAttempt {attempt} failed: {e}")

            if response_text:
                print("\nRAW JUDGE RESPONSE:")
                print("-" * 65)
                print(response_text)
                print("-" * 65)

            if attempt == MAX_RETRIES:
                raise

            time.sleep(10)

    raise RuntimeError(f"Evaluation failed for {record['id']}")




# ============================================================
# VALIDATION
# ============================================================

METRICS = [
    "correctness",
    "faithfulness",
    "answer_relevancy",
    "citation_accuracy"
]



def validate_evaluation(evaluation):

    required_fields = METRICS + [
        "unsupported_claims",
        "citation_issues",
        "overall_observation"
    ]

    missing = [
        field for field in required_fields
        if field not in evaluation
    ]

    if missing:
        raise ValueError(f"Missing fields: {missing}")

    for metric in METRICS:

        if not isinstance(evaluation[metric], dict):
            raise ValueError(f"Invalid structure for {metric}")

        score = evaluation[metric].get("score")

        if (
            not isinstance(score, int)
            or isinstance(score, bool)
            or not 1 <= score <= 5
        ):
            raise ValueError(f"Invalid score for {metric}: {score}")

        if not evaluation[metric].get("reason"):
            raise ValueError(f"Missing reason for {metric}")

    if not isinstance(evaluation["unsupported_claims"], list):
        raise ValueError("unsupported_claims must be a list")

    if not isinstance(evaluation["citation_issues"], list):
        raise ValueError("citation_issues must be a list")

    if not isinstance(evaluation["overall_observation"], str):
        raise ValueError("overall_observation must be a string")



# ============================================================
# SUMMARY
# ============================================================

def create_summary(results):

    summary = {
        "total_questions": len(results),
        "metrics": {}
    }

    all_scores = []

    for metric in METRICS:

        scores = [
            item["evaluation"][metric]["score"]
            for item in results
        ]

        average = sum(scores) / len(scores) if scores else 0

        summary["metrics"][metric] = {
            "average_score": round(average, 2),
            "percentage": round((average / 5) * 100, 2)
        }

        all_scores.extend(scores)

    summary["overall_average"] = round(
        sum(all_scores) / len(all_scores), 2
    ) if all_scores else 0

    summary["overall_percentage"] = round(
        (summary["overall_average"] / 5) * 100, 2
    ) if all_scores else 0

    return summary


# ============================================================
# MAIN
# ============================================================

def main():

    if not INPUT_FILE.exists():
        raise FileNotFoundError(INPUT_FILE)

    with open(INPUT_FILE, "r", encoding="utf-8") as f:
        dataset = json.load(f)

    if not dataset:
        raise ValueError("Input dataset is empty")

    # Resume from existing evaluation results.
    if OUTPUT_FILE.exists():
        with open(OUTPUT_FILE, "r", encoding="utf-8") as f:
            results = json.load(f)
    else:
        results = []

    completed_ids = {item["id"] for item in results}

    print("=" * 65)
    print("ANSWER GENERATION EVALUATION")
    print("=" * 65)

    print(f"Total questions: {len(dataset)}")
    print(f"Already evaluated: {len(completed_ids)}")
    print(f"Remaining: {len(dataset) - len(completed_ids)}")

    for index, record in enumerate(dataset, start=1):

        question_id = record["id"]

        if question_id in completed_ids:
            print(f"\nSkipping {question_id} - already evaluated")
            continue

        print("\n" + "=" * 65)
        print(f"Evaluating {question_id}: {record['question']}")
        print("=" * 65)

        try:
            evaluation = evaluate_with_retry(record)
            validate_evaluation(evaluation)

            result = {
                "id": question_id,
                "batch": record.get("batch"),
                "category": record.get("category"),
                "question": record["question"],
                "evaluation": evaluation
            }

            results.append(result)

            # Save immediately after every successful evaluation.
            with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
                json.dump(results, f, indent=4, ensure_ascii=False)

            completed_ids.add(question_id)

            print("Scores:")

            for metric in METRICS:
                print(
                    f"  {metric}: "
                    f"{evaluation[metric]['score']}/5"
                )

            print("Saved successfully.")

            time.sleep(REQUEST_DELAY)

        except Exception as e:
            print(f"\nFailed to evaluate {question_id}: {e}")
            print("Progress has been saved. You can rerun the script.")
            break

    # Create summary only when all records are evaluated.
    if len(results) == len(dataset):

        summary = create_summary(results)

        with open(SUMMARY_FILE, "w", encoding="utf-8") as f:
            json.dump(summary, f, indent=4, ensure_ascii=False)

        print("\n" + "=" * 65)
        print("FINAL EVALUATION SUMMARY")
        print("=" * 65)

        for metric, values in summary["metrics"].items():
            print(
                f"{metric}: "
                f"{values['average_score']}/5 "
                f"({values['percentage']}%)"
            )

        print(f"\nOverall: {summary['overall_average']}/5")
        print(f"Overall percentage: {summary['overall_percentage']}%")

        print("\nEvaluation completed.")

    else:
        print(
            f"\nProgress: {len(results)}/{len(dataset)} evaluations saved."
        )


if __name__ == "__main__":
    main()
