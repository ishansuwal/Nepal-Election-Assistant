
import sys
import json
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_DIR))

from src.chunking.fixed_size import FixedSizeChunker
from src.chunking.structure_aware import StructureAwareChunker


PROCESSED_DIR = PROJECT_DIR / "data" / "processed"

INPUT_PATH = PROCESSED_DIR / "cleaned_all_pages.json"
OUTPUT_PATH = PROCESSED_DIR / "structure_aware_chunks.json"

CONSTITUTION_KEYWORD = "Constitution of Nepal"


def run_structure_aware_chunking():

    if not INPUT_PATH.exists():
        raise FileNotFoundError(
            "cleaned_all_pages.json not found. Run ingestion first."
        )

    with open(INPUT_PATH, "r", encoding="utf-8") as file:
        pages = json.load(file)

    print(f"Loaded {len(pages)} pages.")

    constitution_pages = [
        page for page in pages
        if CONSTITUTION_KEYWORD in page["source"]
    ]

    other_pages = [
        page for page in pages
        if CONSTITUTION_KEYWORD not in page["source"]
    ]

    if not constitution_pages:
        raise ValueError("Constitution PDF was not found.")

    print(f"Constitution pages: {len(constitution_pages)}")
    print(f"Other document pages: {len(other_pages)}")

    structure_chunker = StructureAwareChunker(
        chunk_size=500,
        encoding_name="cl100k_base"
    )

    fixed_chunker = FixedSizeChunker(
        chunk_size=500,
        overlap=100,
        encoding_name="cl100k_base"
    )

    all_chunks = []

    # --------------------------------------------------
    # 1. Structure-aware chunking for Constitution
    # --------------------------------------------------

    print("\nProcessing Constitution...")

    constitution_chunks = structure_chunker.create_chunks(
        constitution_pages
    )

    constitution_source = constitution_pages[0]["source"]

    source_chunk_index = 0

    for chunk in constitution_chunks:

        pages_in_chunk = chunk["pages"]

        all_chunks.append({
            "chunk_id": f"chunk_{len(all_chunks):05d}",
            "source": constitution_source,
            "page": pages_in_chunk[0],
            "pages": pages_in_chunk,
            "chunk_index": source_chunk_index,
            "text": chunk["text"],
            "token_count": structure_chunker.count_tokens(
                chunk["text"]
            )
        })

        source_chunk_index += 1

    print(f"Constitution chunks: {len(constitution_chunks)}")

    # --------------------------------------------------
    # 2. Fixed-size chunking for other documents
    # --------------------------------------------------

    print("\nProcessing other documents...")

    chunks_by_source = {}

    for page in other_pages:

        source = page["source"]
        page_number = page["page"]
        text = page["text"]

        if source not in chunks_by_source:
            chunks_by_source[source] = 0

        if not text.strip():
            continue

        page_chunks = fixed_chunker.create_chunks(text)

        # Remove tiny extraction-artifact chunks.
        page_chunks = [
            chunk for chunk in page_chunks
            if len(
                fixed_chunker.encoding.encode(chunk.strip())
            ) > 10
        ]

        for chunk in page_chunks:

            all_chunks.append({
                "chunk_id": f"chunk_{len(all_chunks):05d}",
                "source": source,
                "page": page_number,
                "pages": [page_number],
                "chunk_index": chunks_by_source[source],
                "text": chunk,
                "token_count": len(
                    fixed_chunker.encoding.encode(chunk)
                )
            })

            chunks_by_source[source] += 1

    # --------------------------------------------------
    # 3. Save experimental chunks
    # --------------------------------------------------

    with open(OUTPUT_PATH, "w", encoding="utf-8") as file:
        json.dump(
            all_chunks,
            file,
            ensure_ascii=False,
            indent=2
        )

    # --------------------------------------------------
    # 4. Summary
    # --------------------------------------------------

    source_counts = {}

    for chunk in all_chunks:
        source = chunk["source"]
        source_counts[source] = source_counts.get(source, 0) + 1

    print("\n" + "=" * 55)
    print("STRUCTURE-AWARE CHUNKING SUMMARY")
    print("=" * 55)

    print(f"Total pages: {len(pages)}")
    print(f"Total chunks: {len(all_chunks)}")

    print("\nChunks by document:")

    for source, count in source_counts.items():
        print(f"{source}: {count}")

    token_counts = [
        chunk["token_count"] for chunk in all_chunks
    ]

    if token_counts:
        print(
            f"\nAverage chunk size: "
            f"{sum(token_counts) / len(token_counts):.2f}"
        )
        print(f"Smallest chunk: {min(token_counts)}")
        print(f"Largest chunk: {max(token_counts)}")

    print(f"\nSaved to: {OUTPUT_PATH}")
    print("\nStructure-aware chunking completed!")

    return all_chunks


if __name__ == "__main__":
    run_structure_aware_chunking()
