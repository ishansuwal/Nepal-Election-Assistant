
import re
import tiktoken


class StructureAwareChunker:

    def __init__(
        self,
        chunk_size=500,
        encoding_name="cl100k_base"
    ):
        if chunk_size <= 0:
            raise ValueError("chunk_size must be positive.")

        self.chunk_size = chunk_size
        self.encoding = tiktoken.get_encoding(encoding_name)

    def count_tokens(self, text):
        return len(self.encoding.encode(text))



    def split_into_articles(self, pages):
        """
        Identify Constitution articles while preserving page metadata.
        Stop collecting an article when a new Part heading appears.
        """

        articles = []
        current_article = None
        current_number = 0

        article_pattern = re.compile(
            r"^\s*(\d{1,3})\.\s*(.*)$"
        )

        part_pattern = re.compile(
            r"^\s*Part[-\s]*\d+\b",
            re.IGNORECASE
        )

        for page in pages:

            page_number = page["page"]

            for line in page["text"].splitlines():

                stripped = line.strip()
                # Ignore PDF page headers and standalone page numbers.
                if stripped == "www.lawcommission.gov.np":
                    continue

                if stripped.isdigit():
                    continue

                # Stop the previous article at a new Part heading.
                if part_pattern.match(stripped):

                    if current_article is not None:
                        articles.append(current_article)
                        current_article = None

                    continue

                if not stripped:
                    continue

                match = article_pattern.match(stripped)

                if match:

                    number = int(match.group(1))
                    heading_text = match.group(2)

                    # Article numbers are sequential.
                    if number == current_number + 1 and number <= 308:

                        if current_article is not None:
                            articles.append(current_article)

                        current_article = {
                            "article_number": str(number),
                            "segments": []
                        }

                        current_number = number

                        if heading_text:
                            current_article["segments"].append({
                                "page": page_number,
                                "text": heading_text
                            })

                        continue

                if current_article is not None:
                    current_article["segments"].append({
                        "page": page_number,
                        "text": line
                    })

        if current_article is not None:
            articles.append(current_article)

        return articles



    def split_article_into_clauses(self, article):
        """
        Split an article at top-level clause boundaries.
        """

        clauses = []
        current_clause = []

        clause_pattern = re.compile(
            r"^\s*\(\d+\)\s*"
        )

        for segment in article["segments"]:

            line = segment["text"]
            page = segment["page"]

            if clause_pattern.match(line):

                if current_clause:
                    clauses.append(current_clause)

                current_clause = [{
                    "page": page,
                    "text": line
                }]

            elif current_clause:
                current_clause.append({
                    "page": page,
                    "text": line
                })

            elif line.strip():
                current_clause.append({
                    "page": page,
                    "text": line
                })

        if current_clause:
            clauses.append(current_clause)

        return clauses

    def create_article_chunks(self, article):
        """
        Combine clauses until the target chunk size is reached.
        Oversized clauses are split by token count.
        """

        article_title = (
            f"Article {article['article_number']}"
        )

        clauses = self.split_article_into_clauses(article)

        chunks = []
        current_segments = []

        def build_text(segments):
            body = "\n".join(
                segment["text"] for segment in segments
            )

            return f"{article_title}\n{body}".strip()

        def add_chunk(segments):

            if not segments:
                return

            text = build_text(segments)

            pages = sorted(set(
                segment["page"] for segment in segments
            ))

            chunks.append({
                "text": text,
                "pages": pages
            })

        for clause in clauses:

            clause_text = build_text(clause)

            combined_text = build_text(
                current_segments + clause
            )

            if (
                current_segments
                and self.count_tokens(combined_text) > self.chunk_size
            ):
                add_chunk(current_segments)
                current_segments = []

            if self.count_tokens(clause_text) > self.chunk_size:

                if current_segments:
                    add_chunk(current_segments)
                    current_segments = []

                tokens = self.encoding.encode(clause_text)

                for start in range(0, len(tokens), self.chunk_size):

                    token_part = tokens[
                        start:start + self.chunk_size
                    ]

                    text = self.encoding.decode(token_part)

                    pages = sorted(set(
                        segment["page"] for segment in clause
                    ))

                    chunks.append({
                        "text": text,
                        "pages": pages
                    })

            else:
                current_segments.extend(clause)

        if current_segments:
            add_chunk(current_segments)

        return chunks

    def create_chunks(self, pages):

        articles = self.split_into_articles(pages)

        all_chunks = []

        for article in articles:
            all_chunks.extend(
                self.create_article_chunks(article)
            )

        return all_chunks
