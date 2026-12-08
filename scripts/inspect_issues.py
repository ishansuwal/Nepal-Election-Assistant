
from pathlib import Path
import json

PROJECT_DIR = Path(__file__).resolve().parent.parent
REPORT_PATH = (
    PROJECT_DIR
    / "data"
    / "processed"
    / "pdf_quality_report.json"
)

with open(REPORT_PATH, "r", encoding="utf-8") as file:
    report = json.load(file)

target_pdf = "English version- YFD Handbook.pdf"

for item in report["issues"]:

    if item["pdf"] != target_pdf:
        continue

    print(f"\n{'=' * 60}")
    print(f"PAGE {item['page']}")
    print("=" * 60)

    for issue in item["issues"]:
        print(f"\nType: {issue['type']}")
        print(f"Matched: {issue['matched_text']}")
        print(f"Context: {issue['context']}")
