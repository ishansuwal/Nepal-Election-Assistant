
import re


# ==========================================
# 1. YFD HANDBOOK CLEANING
# ==========================================

def clean_yfd_text(text, page_number):
    """
    Apply YFD Handbook-specific text cleaning.

    Other documents are not processed by this function.
    """

    # --------------------------------------------------
    # 1. General text corrections
    # --------------------------------------------------

    replacements = {
        "˝": '"',
        "˛": '"',
        "ˇ": "'",

        "Discours\ne": "Discourse",
        "misinf ormation": "misinformation",
        "tr ust": "trust",
        "Nepal's s constitutional": "Nepal's constitutional",
        "Supp Supporter": "Supporter",
        "c reation date": "creation date",

        "Claim\x13 objection": "Claim-objection",
        "Claim\x13 Objection": "Claim-Objection",
        "Claim\x13objection": "Claim-objection",
        "Claim\x13 Objection Procedure": "Claim-Objection Procedure",
    }

    for old, new in replacements.items():
        text = text.replace(old, new)

    # --------------------------------------------------
    # 2. Normalize dash characters
    # --------------------------------------------------

    for char in ["—", "–", "−"]:
        text = text.replace(char, "-")

    # --------------------------------------------------
    # 3. Page-specific corrections
    # --------------------------------------------------

    # Page 51: Candidate scorecard
    if page_number == 51:

        text = text.replace("0\x13 10", "0-10")
        text = text.replace("0\x1310", "0-10")
        text = text.replace("(010)", "(0-10)")

        text = text.replace(
            "the end, write 2 lines",
            "At the end, write 2 lines"
        )

    # Page 93: Claim-objection terminology
    if page_number == 93:

        text = text.replace(
            "Claim\x13 objection",
            "Claim-objection"
        )

        text = text.replace(
            "Claim\x13objection",
            "Claim-objection"
        )

    # Page 95: Candidate plans
    if page_number == 95:
        text = text.replace("1\x13 2", "1-2")

    # Page 124: Voting instructions
    if page_number == 124:

        page_124_replacements = {
            "Don't ts": "Don'ts",
            "rej ected": "rejected",
            "candi date": "candidate",
            "ne atly": "neatly",
            "d drop": "drop",
            "vo vote": "vote",
            "m may be": "may be",
            "in invalid": "invalid",
            "2\x13 3 stamps": "2-3 stamps",
            "2\x133 stamps": "2-3 stamps",
            'Writing "\x13" with a pen':
                'Writing "✓" with a pen',
            "(P)": "(卐)",
            "(P\n)": "(卐\n)",
        }

        for old, new in page_124_replacements.items():
            text = text.replace(old, new)

        text = text.replace("™", "→")

    # Page 125: Voting checklist
    if page_number == 125:

        page_125_replacements = {
            "si gnature": "signature",
            "don't t stamp": "don't stamp",
        }

        for old, new in page_125_replacements.items():
            text = text.replace(old, new)

    # Page 168: STOP-CHECK-SHARE activity
    if page_number == 168:

        text = text.replace(
            "STOP\x13CHECKSHARE",
            "STOP-CHECK-SHARE"
        )

        text = text.replace(
            "STOPCHECK\x13SHARE",
            "STOP-CHECK-SHARE"
        )

    # --------------------------------------------------
    # 4. Handle DC3 (\x13)
    # --------------------------------------------------

    text = text.replace("\x13", "-")

    # --------------------------------------------------
    # 5. Handle DC4 (\x14)
    # --------------------------------------------------

    text = text.replace("\x14", " ")

    page_corrections = {

        69: {
            "one person one vote": "one person - one vote",
        },

        70: {
            "private decision you can say":
                "private decision; you can say",
        },

        111: {
            "manifesto federal":
                "manifesto: federal",
        },

        114: {
            "comparison and evidence not emotion":
                "comparison and evidence, not emotion",
        },

        123: {
            "cast a vote but":
                "cast a vote, but",

            "Many voters especially":
                "Many voters, especially",

            "under stress may":
                "under stress, may",
        },

        125: {
            "inside the box don't":
                "inside the box; don't",
        },
    }

    for old, new in page_corrections.get(page_number, {}).items():
        text = text.replace(old, new)

    # --------------------------------------------------
    # 6. Handle ENQ (\x05)
    # --------------------------------------------------

    enq_pages = {
        22, 50, 51, 111, 116, 117, 121, 129
    }

    if page_number in enq_pages:
        text = text.replace("\x05", "\n")

    # Leave uncertain ENQ occurrences on pages
    # 6, 112, and 161 untouched.

    # --------------------------------------------------
    # 7. Remove decorative symbols
    # --------------------------------------------------

    decorative_symbols = [
        "✅", "✔", "☑", "☐", "✗", "❌",
        "⭐", "👉", "➡", "➜", "•"
    ]

    for symbol in decorative_symbols:
        text = text.replace(symbol, "")

    # --------------------------------------------------
    # 8. Remove repeated organization header
    # --------------------------------------------------

    text = re.sub(
        r"(?m)^Youth in Federal Discourse\s*$",
        "",
        text
    )

    # --------------------------------------------------
    # 9. Fix common split words
    # --------------------------------------------------

    word_replacements = {
        "Don't ts": "Don'ts",
        "Doˇs s": "Do's",
        "Prov incial": "Provincial",
        "En Enter": "Enter",
        "rej ected": "rejected",
        "candi date": "candidate",
        "si gnature": "signature",
        "ne atly": "neatly",
    }

    for old, new in word_replacements.items():
        text = text.replace(old, new)

    # --------------------------------------------------
    # 10. Clean whitespace
    # --------------------------------------------------

    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\s+([,.;:!?])", r"\1", text)
    text = re.sub(r"\n{3,}", "\n\n", text)

    return text.strip()


# ==========================================
# 2. CLEAN ALL EXTRACTED PAGES
# ==========================================

def clean_pages(pages):
    """
    Clean extracted pages while preserving metadata.

    Args:
        pages: List of dictionaries containing source,
               page, and text.

    Returns:
        List of cleaned page dictionaries.
    """

    YFD_FILENAME = "English version- YFD Handbook.pdf"

    cleaned_pages = []

    for page in pages:

        source = page["source"]
        page_number = page["page"]
        original_text = page["text"]

        if source == YFD_FILENAME:

            cleaned_text = clean_yfd_text(
                original_text,
                page_number
            )

        else:
            # Preserve other documents without applying
            # YFD-specific corrections.
            cleaned_text = original_text.strip()

        cleaned_pages.append({
            "source": source,
            "page": page_number,
            "text": cleaned_text
        })

    print(f"Cleaned {len(cleaned_pages)} pages.")

    return cleaned_pages
