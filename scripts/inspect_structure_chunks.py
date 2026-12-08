
import json

from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parents[1]
CHUNKS_PATH = (
    PROJECT_DIR / "data" / "processed"
    / "structure_aware_chunks.json"
)

with open(CHUNKS_PATH, "r", encoding="utf-8") as file:
    chunks = json.load(file)

small_chunks = [
    chunk for chunk in chunks
    if chunk["token_count"] <= 10
]

print(f"Total chunks: {len(chunks)}")
print(f"Chunks with 10 tokens or fewer: {len(small_chunks)}")

for chunk in small_chunks[:30]:

    print("\n" + "=" * 60)
    print(f"ID: {chunk['chunk_id']}")
    print(f"Source: {chunk['source']}")
    print(f"Page: {chunk['page']}")
    print(f"Tokens: {chunk['token_count']}")
    print(f"Text: {repr(chunk['text'])}")
