
from pathlib import Path
import fitz
import json
import re
from collections import defaultdict

PROJECT_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = PROJECT_DIR / "data" / "raw"
REPORT_DIR = PROJECT_DIR / "data" / "processed"

REPORT_DIR.mkdir(parents=True, exist_ok=True)

# Known encoding artifacts found during previous inspections
KNOWN_ARTIFACTS = {
    "Control character ": "\x13",
    "Control character ": "\x14",
    "Control character ": "\x05",
}

# Suspicious character patterns
SUSPICIOUS_PATTERNS = {
    "Control characters": re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f]"),
    "Replacement character": re.compile(r"\uFFFD"),
    "Trademark symbol": re.compile(r"™"),
    "Euro symbol": re.compile(r"€"),
}

pdf_files = sorted(RAW_DIR.glob("*.pdf"))

if not pdf_files:
    raise FileNotFoundError(
        "No PDFs found. Place your PDFs inside data/raw/"
    )

all_issues = []
pdf_summaries = []

print(f"Found {len(pdf_files)} PDF(s).\n")

for pdf_path in pdf_files:

    print(f"Checking: {pdf_path.name}")

    doc = fitz.open(pdf_path)

    total_chars = 0
    pages_with_issues = set()
    category_counts = defaultdict(int)

    for page_number, page in enumerate(doc, start=1):

        text = page.get_text("text")
        total_chars += len(text)

        page_issues = []

        # 1. Detect known encoding artifacts
        for artifact_name, artifact_char in KNOWN_ARTIFACTS.items():

            for match in re.finditer(
                re.escape(artifact_char), text
            ):
                start = max(0, match.start() - 50)
                end = min(len(text), match.end() + 50)

                page_issues.append({
                    "type": artifact_name,
                    "matched_text": repr(match.group()),
                    "context": text[start:end].replace("\n", " ")
                })

                category_counts[artifact_name] += 1

        # 2. Detect other suspicious characters
        for issue_name, pattern in SUSPICIOUS_PATTERNS.items():

            # Avoid counting control characters twice
            if issue_name == "Control characters":
                continue

            for match in pattern.finditer(text):
                start = max(0, match.start() - 50)
                end = min(len(text), match.end() + 50)

                page_issues.append({
                    "type": issue_name,
                    "matched_text": repr(match.group()),
                    "context": text[start:end].replace("\n", " ")
                })

                category_counts[issue_name] += 1

        # 3. Save page-level issues
        if page_issues:

            pages_with_issues.add(page_number)

            all_issues.append({
                "pdf": pdf_path.name,
                "page": page_number,
                "issues": page_issues
            })

    summary = {
        "pdf": pdf_path.name,
        "total_pages": len(doc),
        "total_characters": total_chars,
        "pages_with_suspicious_text": len(pages_with_issues),
        "issue_counts": dict(category_counts)
    }

    pdf_summaries.append(summary)

    print(f"  Pages: {len(doc)}")
    print(
        f"  Pages with suspicious text: "
        f"{len(pages_with_issues)}"
    )

    for category, count in category_counts.items():
        print(f"  {category}: {count}")

    print()

    doc.close()


# 4. Save JSON report
report = {
    "pdf_summaries": pdf_summaries,
    "issues": all_issues
}

json_path = REPORT_DIR / "pdf_quality_report.json"

with open(json_path, "w", encoding="utf-8") as file:
    json.dump(
        report,
        file,
        ensure_ascii=False,
        indent=2
    )


# 5. Save readable TXT report
txt_path = REPORT_DIR / "pdf_quality_report.txt"

with open(txt_path, "w", encoding="utf-8") as file:

    file.write("========== PDF QUALITY SUMMARY ==========\n\n")

    for summary in pdf_summaries:

        file.write(
            f"PDF: {summary['pdf']}\n"
            f"Pages: {summary['total_pages']}\n"
            f"Characters: {summary['total_characters']:,}\n"
            f"Pages with suspicious text: "
            f"{summary['pages_with_suspicious_text']}\n"
        )

        for category, count in summary["issue_counts"].items():
            file.write(f"  {category}: {count}\n")

        file.write("\n")

    file.write("\n========== DETECTED ISSUES ==========\n")

    for item in all_issues:

        file.write(
            f"\nPDF: {item['pdf']}\n"
            f"Page: {item['page']}\n"
        )

        for issue in item["issues"]:

            file.write(
                f"  Type: {issue['type']}\n"
                f"  Match: {issue['matched_text']}\n"
                f"  Context: {issue['context']}\n\n"
            )


# 6. Final summary
print("========== AUDIT COMPLETED ==========")
print(f"PDFs checked: {len(pdf_files)}")
print(f"Pages with suspicious text: {len(all_issues)}")
print(f"JSON report: {json_path}")
print(f"Text report: {txt_path}")
