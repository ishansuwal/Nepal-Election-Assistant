
import sys
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_DIR))

from src.retrieval.retriever import retrieve


if __name__ == "__main__":

    query = "What are the functions, duties and powers of the Election Commission under Article 246?"

    results = retrieve(query)

    for i, result in enumerate(results, 1):

        print(f"\n{'=' * 60}")
        print(f"Result {i} | Score: {result['score']:.4f}")
        print(f"Source: {result['source']}")
        print(f"Page: {result['page']}")
        print(f"Chunk: {result['chunk_id']}")
        print("-" * 60)
        print(result["text"])
