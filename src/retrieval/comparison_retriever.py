
import json
import sys
from pathlib import Path


PROJECT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_DIR))
from src.retrieval.embeddings import EmbeddingModel
from src.retrieval.vector_store import FAISSVectorStore


PROJECT_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = PROJECT_DIR / "data" / "processed"


class ComparisonRetriever:

    def __init__(
        self,
        chunks_filename,
        index_filename,
        embedding_model,
        top_k=5,
        neighbor_threshold=0.50
    ):

        self.top_k = top_k
        self.neighbor_threshold = neighbor_threshold
        self.embedding_model = embedding_model

        self.vector_store = FAISSVectorStore(
            DATA_DIR / index_filename
        )

        chunks_path = DATA_DIR / chunks_filename

        if not chunks_path.exists():
            raise FileNotFoundError(
                f"Chunks file not found: {chunks_path}"
            )

        with open(chunks_path, "r", encoding="utf-8") as file:
            self.chunks = json.load(file)

        if self.vector_store.index.ntotal != len(self.chunks):
            raise ValueError(
                f"{index_filename} and {chunks_filename} "
                "have different sizes."
            )

    def retrieve(self, query, top_k=None):

        if not query.strip():
            return []

        if top_k is None:
            top_k = self.top_k

        query_embedding = self.embedding_model.encode([query])

        scores, indices = self.vector_store.search(
            query_embedding,
            top_k
        )

        selected_chunks = {}

        for score, idx in zip(scores[0], indices[0]):

            if idx == -1:
                continue

            selected_chunks[int(idx)] = float(score)

        # Find neighboring chunks.
        neighbor_candidates = set()

        for idx in list(selected_chunks.keys()):

            current_chunk = self.chunks[idx]

            for neighbor_idx in [idx - 1, idx + 1]:

                if (
                    neighbor_idx < 0
                    or neighbor_idx >= len(self.chunks)
                ):
                    continue

                neighbor = self.chunks[neighbor_idx]

                if neighbor["source"] != current_chunk["source"]:
                    continue

                neighbor_candidates.add(neighbor_idx)

        # Score neighboring chunks.
        if neighbor_candidates:

            candidate_indices = sorted(neighbor_candidates)

            candidate_texts = [
                self.chunks[idx]["text"]
                for idx in candidate_indices
            ]

            neighbor_embeddings = self.embedding_model.encode(
                candidate_texts
            )

            similarities = neighbor_embeddings @ query_embedding[0]

            for idx, similarity in zip(
                candidate_indices,
                similarities
            ):

                similarity = float(similarity)

                if similarity >= self.neighbor_threshold:
                    selected_chunks[idx] = similarity

        # Prepare ranked results.
        results = []

        ranked_indices = sorted(
            selected_chunks,
            key=lambda idx: selected_chunks[idx],
            reverse=True
        )

        for idx in ranked_indices:

            chunk = self.chunks[idx]

            results.append({
                "score": selected_chunks[idx],
                "chunk_id": chunk["chunk_id"],
                "source": chunk["source"],
                "page": chunk["page"],
                "text": chunk["text"]
            })

        return results


class RetrievalComparison:

    def __init__(self, neighbor_threshold=0.50):

        embedding_model = EmbeddingModel()

        self.baseline = ComparisonRetriever(
            chunks_filename="chunks.json",
            index_filename="election_index.faiss",
            embedding_model=embedding_model,
            neighbor_threshold=neighbor_threshold
        )

        self.experimental = ComparisonRetriever(
            chunks_filename="structure_aware_chunks.json",
            index_filename="structure_aware_index.faiss",
            embedding_model=embedding_model,
            neighbor_threshold=neighbor_threshold
        )
