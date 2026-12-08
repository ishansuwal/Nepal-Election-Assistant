
from pathlib import Path
import json

PROJECT_DIR = Path(__file__).resolve().parent.parent
PROCESSED_DIR = PROJECT_DIR / "data" / "processed"

INPUT_PATH = PROCESSED_DIR / "cleaned_pages.json"

CONTROL_CHARS = {
    "\x13": "DC3",
    "\x14": "DC4",
    "\x05": "ENQ",
}

with open(INPUT_PATH, "r", encoding="utf-8") as file:
    pages = json.load(file)

total = 0

for page in pages:
    text = page["text"]
    found = []

    for char, name in CONTROL_CHARS.items():
        count = text.count(char)

        if count:
            found.append((name, char, count))
            total += count

    if not found:
        continue

    print(f"\n{'=' * 60}")
    print(f"PAGE {page['page']}")
    print("=" * 60)

    for name, char, count in found:
        print(f"\n{name}: {count} occurrence(s)")

        start = 0

        while True:
            index = text.find(char, start)

            if index == -1:
                break

            before = text[max(0, index - 65):index]
            after = text[index + 1:index + 65]

            print(f"  ...{before}[{name}]{after}...")

            start = index + 1

print("\n========== AUDIT SUMMARY ==========")
print(f"Remaining control characters: {total}")
