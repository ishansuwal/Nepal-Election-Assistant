
from pathlib import Path
import json

from src.chunking.fixed_size import FixedSizeChunker


PROJECT_DIR = Path(__file__).resolve().parents[2]

PROCESSED_DIR = PROJECT_DIR / "data" / "processed"

INPUT_PATH = PROCESSED_DIR / "cleaned_all_pages.json"
OUTPUT_PATH = PROCESSED_DIR / "chunks.json"


def run_chunking():

    if not INPUT_PATH.exists():
        raise FileNotFoundError(
            "cleaned_all_pages.json not found. Run ingestion first."
        )

    with open(INPUT_PATH, "r", encoding="utf-8") as file:
        pages = json.load(file)

    print(f"Loaded {len(pages)} pages.")

    chunker = FixedSizeChunker(
        chunk_size=500,
        overlap=100,
        encoding_name="cl100k_base"
    )

    all_chunks = []
    chunk_id = 0

    for page in pages:

        source = page["source"]
        page_number = page["page"]
        text = page["text"]

        if not text.strip():
            continue

        page_chunks = chunker.create_chunks(text)

        for chunk_index, chunk in enumerate(page_chunks):

            all_chunks.append({
                "chunk_id": f"chunk_{chunk_id:05d}",
                "source": source,
                "page": page_number,
                "chunk_index": chunk_index,
                "text": chunk,
                "token_count": len(
                    chunker.encoding.encode(chunk)
                )
            })

            chunk_id += 1

    with open(OUTPUT_PATH, "w", encoding="utf-8") as file:
        json.dump(
            all_chunks,
            file,
            ensure_ascii=False,
            indent=2
        )

    total_tokens = sum(
        chunk["token_count"] for chunk in all_chunks
    )

    chunk_sizes = [
        chunk["token_count"] for chunk in all_chunks
    ]

    print("\n========== CHUNKING SUMMARY ==========")
    print(f"Pages processed: {len(pages)}")
    print(f"Total chunks: {len(all_chunks)}")
    print(f"Total chunk tokens: {total_tokens:,}")

    if chunk_sizes:
        print(f"Average chunk size: {sum(chunk_sizes) / len(chunk_sizes):.2f}")
        print(f"Smallest chunk: {min(chunk_sizes)}")
        print(f"Largest chunk: {max(chunk_sizes)}")

    print("\nChunk size: 500")
    print("Chunk overlap: 100")
    print("Tokenizer: cl100k_base")
    print(f"\nOutput saved to: {OUTPUT_PATH}")
    print("\nChunking completed successfully!")

    return all_chunks
