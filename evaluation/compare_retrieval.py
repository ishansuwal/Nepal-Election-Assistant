
from pathlib import Path

import sys
from pathlib import Path


PROJECT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_DIR))


from src.retrieval.embeddings import EmbeddingModel
from src.retrieval.vector_store import FAISSVectorStore

PROJECT_DIR = Path(__file__).resolve().parents[1]
PROCESSED_DIR = PROJECT_DIR / "data" / "processed"

embedding_model = EmbeddingModel()
vector_store = FAISSVectorStore(
    PROCESSED_DIR / "election_index.faiss"
)

queries = {
    "Q11": {
        "target": "chunk_00217",
        "variations": [
            "How many members make up the Election Commission of Nepal, and what is its leadership structure?",
            "Who is the chairperson of the Election Commission and how many commissioners are there?",
            "The Election Commission consists of the Chief Election Commissioner and four other Commissioners.",
        ],
    },
    "Q16": {
        "target": "chunk_00313",
        "variations": [
            "What is proportional representation in Nepal's electoral system?",
            "What are the main features of the proportional representation electoral system?",
            "Under proportional representation, voters vote for political parties and seats are allocated proportionally.",
        ],
    },
}

K = 50

for question_id, item in queries.items():
    print("\n" + "=" * 70)
    print(question_id)
    print("=" * 70)

    for query in item["variations"]:
        embedding = embedding_model.encode([query])
        scores, indices = vector_store.search(embedding, top_k=K)

        retrieved_ids = [
            int(idx) for idx in indices[0] if idx >= 0
        ]

        target_index = None

        # Convert FAISS index positions to chunk IDs.
        # chunks.json is ordered in the same way as the FAISS index.
        import json

        with open(
            PROCESSED_DIR / "chunks.json",
            "r",
            encoding="utf-8"
        ) as f:
            chunks = json.load(f)

        chunk_ids = [chunks[idx]["chunk_id"] for idx in retrieved_ids]

        if item["target"] in chunk_ids:
            rank = chunk_ids.index(item["target"]) + 1
            score = float(scores[0][rank - 1])
        else:
            rank = None
            score = None

        print(f"\nQuery: {query}")
        print(f"Target rank: {rank}")
        print(f"Similarity: {score}")

