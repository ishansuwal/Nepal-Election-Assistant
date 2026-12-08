
from src.retrieval.comparison_retriever import RetrievalComparison


def main():
    comparison = RetrievalComparison()

    question = (
        "What are the functions, duties and powers "
        "of the Election Commission of Nepal?"
    )

    print("\n" + "=" * 65)
    print("BASELINE RETRIEVER")
    print("=" * 65)

    baseline_results = comparison.baseline.retrieve(question, top_k=5)

    for result in baseline_results:
        print(
            f"{result['chunk_id']} | "
            f"Page: {result['page']} | "
            f"Score: {result['score']:.4f}"
        )

    print("\n" + "=" * 65)
    print("STRUCTURE-AWARE RETRIEVER")
    print("=" * 65)

    experimental_results = comparison.experimental.retrieve(
        question,
        top_k=5
    )

    for result in experimental_results:
        print(
            f"{result['chunk_id']} | "
            f"Page: {result['page']} | "
            f"Score: {result['score']:.4f}"
        )

    print("\nComparison retriever test completed.")


if __name__ == "__main__":
    main()
