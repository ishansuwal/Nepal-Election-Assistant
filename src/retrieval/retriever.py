
import json
from pathlib import Path

from src.retrieval.embeddings import EmbeddingModel
from src.retrieval.vector_store import FAISSVectorStore


PROJECT_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = PROJECT_DIR / "data" / "processed"


class Retriever:

    def __init__(self, top_k=5, neighbor_threshold=0.50):

        self.top_k = top_k
        self.neighbor_threshold = neighbor_threshold

        # Initialize embedding model
        self.embedding_model = EmbeddingModel()

        # Initialize FAISS vector store
        self.vector_store = FAISSVectorStore(
            DATA_DIR / "election_index.faiss"
        )

        # Load chunk metadata and text
        chunks_path = DATA_DIR / "chunks.json"

        if not chunks_path.exists():
            raise FileNotFoundError(
                f"Chunks file not found: {chunks_path}"
            )

        with open(chunks_path, "r", encoding="utf-8") as file:
            self.chunks = json.load(file)

        if self.vector_store.index.ntotal != len(self.chunks):
            raise ValueError(
                "FAISS index and chunks.json have different sizes. "
                "Rebuild the index."
            )

    def retrieve(self, query, top_k=None):

        if not query.strip():
            return []

        if top_k is None:
            top_k = self.top_k

        # Step 1: Retrieve original top-k chunks
        query_embedding = self.embedding_model.encode([query])

        scores, indices = self.vector_store.search(
            query_embedding,
            top_k
        )

        # Store results by chunk position to avoid duplicates
        selected_chunks = {}

        for score, idx in zip(scores[0], indices[0]):

            if idx == -1:
                continue

            selected_chunks[int(idx)] = float(score)

        # Step 2: Examine neighboring chunks
        neighbor_candidates = set()

        for idx in list(selected_chunks.keys()):

            current_chunk = self.chunks[idx]

            for neighbor_idx in [idx - 1, idx + 1]:

                if neighbor_idx < 0 or neighbor_idx >= len(self.chunks):
                    continue

                neighbor = self.chunks[neighbor_idx]

                # Only consider chunks from the same document
                if neighbor["source"] != current_chunk["source"]:
                    continue

                neighbor_candidates.add(neighbor_idx)

        # Step 3: Calculate neighbor relevance
        if neighbor_candidates:

            candidate_indices = sorted(neighbor_candidates)

            candidate_texts = [
                self.chunks[idx]["text"]
                for idx in candidate_indices
            ]

            neighbor_embeddings = self.embedding_model.encode(
                candidate_texts
            )

            # Normalized embeddings allow cosine similarity
            similarities = neighbor_embeddings @ query_embedding[0]

            for idx, similarity in zip(candidate_indices, similarities):

                similarity = float(similarity)

                if similarity >= self.neighbor_threshold:
                    selected_chunks[idx] = similarity

        # Step 4: Prepare final results in document order
        results = []

        for idx in sorted(
            selected_chunks,
            key=lambda i: selected_chunks[i],
            reverse=True
        ):

            chunk = self.chunks[idx]

            results.append({
                "score": selected_chunks[idx],
                "chunk_id": chunk["chunk_id"],
                "source": chunk["source"],
                "page": chunk["page"],
                "text": chunk["text"]
            })

        return results


# Shared retriever instance
retriever = Retriever()


def retrieve(query, top_k=5):
    return retriever.retrieve(query, top_k)
