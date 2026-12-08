
from pathlib import Path
import json

from src.ingestion.pdf_loader import extract_pdfs
from src.ingestion.cleaner import clean_pages


PROJECT_DIR = Path(__file__).resolve().parents[2]

RAW_DIR = PROJECT_DIR / "data" / "raw"
PROCESSED_DIR = PROJECT_DIR / "data" / "processed"


def save_pages(pages, json_path, txt_path):
    """Save structured page data and readable text."""

    with open(json_path, "w", encoding="utf-8") as file:
        json.dump(
            pages,
            file,
            ensure_ascii=False,
            indent=2
        )

    with open(txt_path, "w", encoding="utf-8") as file:

        for page in pages:
            file.write(
                f"\n\n{'=' * 60}\n"
                f"SOURCE: {page['source']}\n"
                f"PAGE: {page['page']}\n"
                f"{'=' * 60}\n\n"
                f"{page['text']}"
            )


def run_ingestion():
    """Run the complete PDF extraction and cleaning pipeline."""

    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Extract PDF text
    pages = extract_pdfs(RAW_DIR)

    save_pages(
        pages,
        PROCESSED_DIR / "all_pages.json",
        PROCESSED_DIR / "all_extracted_text.txt"
    )

    # 2. Clean extracted text
    cleaned_pages = clean_pages(pages)

    save_pages(
        cleaned_pages,
        PROCESSED_DIR / "cleaned_all_pages.json",
        PROCESSED_DIR / "cleaned_all_text.txt"
    )

    print("\n========== INGESTION COMPLETE ==========")
    print(f"Total pages: {len(cleaned_pages)}")
    print(f"Documents: {len(set(p['source'] for p in cleaned_pages))}")

    print(f"\nExtracted data: {PROCESSED_DIR / 'all_pages.json'}")
    print(f"Cleaned data: {PROCESSED_DIR / 'cleaned_all_pages.json'}")

    return cleaned_pages
