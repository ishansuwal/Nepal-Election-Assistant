
import json
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parents[1]

with open(
    PROJECT_DIR / "data/processed/chunks.json",
    "r",
    encoding="utf-8"
) as f:
    chunks = json.load(f)

target_ids = [
    "chunk_00217",
    "chunk_00218",
    "chunk_00219",
    "chunk_00312",
    "chunk_00313"
]

for chunk in chunks:
    if chunk["chunk_id"] in target_ids:
        print("\n" + "=" * 80)
        print("CHUNK:", chunk["chunk_id"])
        print("SOURCE:", chunk["source"])
        print("PAGE:", chunk["page"])
        print("=" * 80)
        print(chunk["text"])
