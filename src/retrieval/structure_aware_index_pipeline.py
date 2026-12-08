
import sys
import json
import numpy as np
import faiss

from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_DIR))

PROCESSED_DIR = PROJECT_DIR / "data" / "processed"

EMBEDDINGS_PATH = PROCESSED_DIR / "structure_aware_embeddings.npy"
CHUNKS_PATH = PROCESSED_DIR / "structure_aware_chunks.json"
INDEX_PATH = PROCESSED_DIR / "structure_aware_index.faiss"


def run_index_pipeline():

    if not EMBEDDINGS_PATH.exists():
        raise FileNotFoundError(
            "Experimental embeddings not found."
        )

    if not CHUNKS_PATH.exists():
        raise FileNotFoundError(
            "Experimental chunks not found."
        )

    embeddings = np.load(EMBEDDINGS_PATH)

    with open(CHUNKS_PATH, "r", encoding="utf-8") as file:
        chunks = json.load(file)

    print(f"Loaded embeddings: {embeddings.shape}")
    print(f"Loaded chunks: {len(chunks)}")

    if embeddings.shape[0] != len(chunks):
        raise ValueError(
            "Embedding count does not match chunk count."
        )

    if embeddings.dtype != np.float32:
        raise ValueError("Embeddings must be float32.")

    # Create an exact inner-product index.
    dimension = embeddings.shape[1]

    index = faiss.IndexFlatIP(dimension)

    # Add normalized embeddings.
    index.add(embeddings)

    if index.ntotal != len(chunks):
        raise ValueError(
            "FAISS vector count does not match chunk count."
        )

    # Save experimental index separately.
    faiss.write_index(index, str(INDEX_PATH))

    # Reload to verify saved index.
    loaded_index = faiss.read_index(str(INDEX_PATH))

    print("\n" + "=" * 50)
    print("EXPERIMENTAL FAISS INDEX SUMMARY")
    print("=" * 50)

    print(f"Index type: {type(loaded_index).__name__}")
    print(f"Total vectors: {loaded_index.ntotal}")
    print(f"Vector dimension: {loaded_index.d}")
    print(f"Metric: Inner Product")

    print(f"\nSaved index: {INDEX_PATH}")
    print("\nExperimental FAISS indexing completed!")


if __name__ == "__main__":
    run_index_pipeline()
