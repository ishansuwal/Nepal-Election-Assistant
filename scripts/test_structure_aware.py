
import json

import sys
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_DIR))

from src.chunking.structure_aware import StructureAwareChunker


PROJECT_DIR = Path(__file__).resolve().parents[1]

INPUT_PATH = (
    PROJECT_DIR
    / "data"
    / "processed"
    / "cleaned_all_pages.json"
)

with open("data/processed/cleaned_all_pages.json", "r", encoding="utf-8") as f:
    pages = json.load(f)

constitution_pages = [
    page for page in pages
    if "Constitution of Nepal" in page["source"]
]

chunker = StructureAwareChunker()

articles = chunker.split_into_articles(constitution_pages)

article_247 = next(
    a for a in articles
    if a["article_number"] == "247"
)

print("Segments belonging to Article 247:")

for segment in article_247["segments"]:
    if segment["page"] in [135, 136]:
        print(
            f"Page {segment['page']}: "
            f"{repr(segment['text'])}"
        )

for number in ["245", "246", "247"]:

    article = next(
        a for a in articles
        if a["article_number"] == number
    )

    chunks = chunker.create_article_chunks(article)

    print(f"\n{'=' * 60}")
    print(f"ARTICLE {number} | Chunks: {len(chunks)}")

    for i, chunk in enumerate(chunks, 1):
        print(f"\nChunk {i}")
        print(f"Pages: {chunk['pages']}")
        print(f"Tokens: {chunker.count_tokens(chunk['text'])}")
        print(chunk["text"][:500])