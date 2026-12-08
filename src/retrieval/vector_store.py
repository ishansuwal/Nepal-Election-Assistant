
from pathlib import Path
import faiss


class FAISSVectorStore:

    def __init__(self, index_path):

        index_path = Path(index_path)

        if not index_path.exists():
            raise FileNotFoundError(
                f"FAISS index not found: {index_path}"
            )

        self.index = faiss.read_index(str(index_path))

    def search(self, query_embedding, top_k=5):

        scores, indices = self.index.search(
            query_embedding,
            top_k
        )

        return scores, indices
