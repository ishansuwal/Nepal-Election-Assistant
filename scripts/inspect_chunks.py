
import json

with open("data/processed/chunks.json", "r", encoding="utf-8") as f:
    chunks = json.load(f)

for chunk in chunks:
    if chunk["chunk_id"] in ["chunk_00218", "chunk_00219"]:
        print("\n" + "=" * 70)
        print("Chunk:", chunk["chunk_id"])
        print("Source:", chunk["source"])
        print("Page:", chunk["page"])
        print("=" * 70)
        print(chunk["text"])
