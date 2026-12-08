
import sys
from pathlib import Path


PROJECT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_DIR))

from src.retrieval.retriever import retrieve

queries = {
    "Q11": [
        "How many members are there in the Election Commission?",
        "What is the composition of the Election Commission of Nepal?",
        "Who is the chairperson of the Election Commission and how many commissioners are there?",
        "The Election Commission consists of the Chief Election Commissioner and four other Commissioners."
    ],

    "Q16": [
        "How does proportional representation work in Nepal?",
        "What are the main features of the proportional representation electoral system?",
        "Under proportional representation, voters vote for political parties and seats are allocated proportionally.",
        "How are political parties and their candidates represented under the PR electoral system?"
    ]
}

targets = {
    "Q11": "chunk_00217",
    "Q16": "chunk_00313"
}

for question_id, variations in queries.items():

    print("\n" + "=" * 75)
    print(question_id)
    print("=" * 75)

    for query in variations:

        results = retrieve(query, top_k=50)

        target_rank = None
        target_score = None

        for rank, result in enumerate(results, start=1):

            if result["chunk_id"] == targets[question_id]:
                target_rank = rank
                target_score = result["score"]
                break

        print("\nQuery:", query)

        if target_rank:
            print("Target rank:", target_rank)
            print("Similarity:", round(target_score, 4))
        else:
            print("Target not found in top 50.")
