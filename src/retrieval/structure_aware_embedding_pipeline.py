
import sys
import json
import numpy as np
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_DIR))

from src.retrieval.embeddings import EmbeddingModel


PROCESSED_DIR = PROJECT_DIR / "data" / "processed"

CHUNKS_PATH = PROCESSED_DIR / "structure_aware_chunks.json"
EMBEDDINGS_PATH = PROCESSED_DIR / "structure_aware_embeddings.npy"
INFO_PATH = PROCESSED_DIR / "structure_aware_embedding_info.json"


def run_embedding_pipeline():

    if not CHUNKS_PATH.exists():
        raise FileNotFoundError(
            "structure_aware_chunks.json not found. "
            "Run structure-aware chunking first."
        )

    with open(CHUNKS_PATH, "r", encoding="utf-8") as file:
        chunks = json.load(file)

    if not chunks:
        raise ValueError("No chunks found.")

    print(f"Loaded {len(chunks)} experimental chunks.")

    texts = [chunk["text"] for chunk in chunks]

    print("\nLoading embedding model...")

    embedding_model = EmbeddingModel()

    print("Generating embeddings...")

    embeddings = embedding_model.encode(texts)

    # Validate embedding output.
    if embeddings.shape[0] != len(chunks):
        raise ValueError(
            "Embedding count does not match chunk count."
        )

    if embeddings.dtype != np.float32:
        raise ValueError("Embeddings must have float32 dtype.")

    if not np.allclose(
        np.linalg.norm(embeddings, axis=1),
        1.0,
        atol=1e-5
    ):
        raise ValueError("Embeddings are not normalized.")

    # Save experimental embeddings separately.
    np.save(EMBEDDINGS_PATH, embeddings)

    embedding_info = {
        "model_name": "sentence-transformers/all-MiniLM-L6-v2",
        "total_chunks": len(chunks),
        "embedding_dimension": int(embeddings.shape[1]),
        "dtype": str(embeddings.dtype),
        "normalized": True,
        "chunking_method": "structure_aware_hybrid"
    }

    with open(INFO_PATH, "w", encoding="utf-8") as file:
        json.dump(
            embedding_info,
            file,
            indent=2
        )

    print("\n" + "=" * 50)
    print("EXPERIMENTAL EMBEDDING SUMMARY")
    print("=" * 50)

    print(f"Chunks: {len(chunks)}")
    print(f"Embedding shape: {embeddings.shape}")
    print(f"Dimension: {embeddings.shape[1]}")
    print(f"Data type: {embeddings.dtype}")
    print("Normalized: True")

    print(f"\nSaved embeddings: {EMBEDDINGS_PATH}")
    print(f"Saved metadata: {INFO_PATH}")

    print("\nExperimental embedding generation completed!")


if __name__ == "__main__":
    run_embedding_pipeline()
