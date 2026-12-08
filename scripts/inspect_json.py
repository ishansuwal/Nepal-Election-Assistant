
import json
from pathlib import Path

json_path = Path("data/processed/pages.json")

with open(json_path, "r", encoding="utf-8") as file:
    pages = json.load(file)

print("Total pages:", len(pages))

for page_number in [1, 3, 92, 95, 170, 173]:

    page = next(
        (item for item in pages if item["page"] == page_number),
        None
    )

    if page:
        print(f"\n{'=' * 50}")
        print(f"PAGE {page_number}")
        print(f"{'=' * 50}")
        print(page["text"][:1500])
