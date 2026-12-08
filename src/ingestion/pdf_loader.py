
from pathlib import Path
import fitz


def extract_pdfs(raw_dir):
    """
    Extract text from every PDF in raw_dir.

    Returns:
        List of dictionaries containing source, page, and text.
    """

    raw_dir = Path(raw_dir)
    pdf_files = sorted(raw_dir.glob("*.pdf"))

    if not pdf_files:
        raise FileNotFoundError(
            f"No PDFs found in {raw_dir}"
        )

    print(f"Found {len(pdf_files)} PDF files.")

    all_pages = []
    total_empty_pages = 0

    for pdf_path in pdf_files:

        print(f"\nProcessing: {pdf_path.name}")

        document_pages = []

        with fitz.open(pdf_path) as doc:

            for page_number, page in enumerate(doc, start=1):

                text = page.get_text("text").strip()

                if not text:
                    total_empty_pages += 1

                document_pages.append({
                    "source": pdf_path.name,
                    "page": page_number,
                    "text": text
                })

        total_chars = sum(
            len(item["text"]) for item in document_pages
        )

        empty_pages = [
            item["page"]
            for item in document_pages
            if not item["text"]
        ]

        print(f"  Total pages: {len(document_pages)}")
        print(f"  Total characters: {total_chars:,}")
        print(f"  Empty pages: {len(empty_pages)}")

        if empty_pages:
            print(f"  Empty page numbers: {empty_pages}")

        all_pages.extend(document_pages)

    print("\n========== EXTRACTION SUMMARY ==========")
    print(f"PDF files processed: {len(pdf_files)}")
    print(f"Total pages: {len(all_pages)}")
    print(f"Total empty pages: {total_empty_pages}")

    return all_pages
