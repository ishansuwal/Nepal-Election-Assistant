
import sys
from pathlib import Path


PROJECT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_DIR))

from src.retrieval.retriever import retrieve

queries = [
    {
        "id": "Q11",
        "question": "How many members make up the Election Commission of Nepal, and what is its leadership structure?",
        "target": "chunk_00217"
    },
    {
        "id": "Q16",
        "question": "What is proportional representation in Nepal's electoral system?",
        "target": "chunk_00313"
    }
]

for item in queries:

    print("\n" + "=" * 70)
    print(item["id"])
    print("=" * 70)

    results = retrieve(item["question"], top_k=50)

    for rank, result in enumerate(results, start=1):

        if result["chunk_id"] == item["target"]:

            print("Target chunk:", item["target"])
            print("Rank:", rank)
            print("Similarity:", round(result["score"], 4))
            break

    else:
        print("Target chunk not found in top 50.")
