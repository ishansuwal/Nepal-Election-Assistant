
import tiktoken
from src.chunking.base import BaseChunker


class FixedSizeChunker(BaseChunker):

    def __init__(
        self,
        chunk_size=500,
        overlap=100,
        encoding_name="cl100k_base"
    ):
        if chunk_size <= 0:
            raise ValueError("chunk_size must be positive.")

        if overlap < 0 or overlap >= chunk_size:
            raise ValueError("overlap must be >= 0 and smaller than chunk_size.")

        self.chunk_size = chunk_size
        self.overlap = overlap
        self.encoding = tiktoken.get_encoding(encoding_name)

    def create_chunks(self, text):

        tokens = self.encoding.encode(text)
        chunks = []

        start = 0

        while start < len(tokens):

            end = min(start + self.chunk_size, len(tokens))

            chunk_tokens = tokens[start:end]
            chunk_text = self.encoding.decode(chunk_tokens)

            if chunk_text.strip():
                chunks.append(chunk_text.strip())

            if end == len(tokens):
                break

            start = end - self.overlap

        return chunks
