
from src.retrieval.final_retriever import retrieve
from src.generation.generator import AnswerGenerator


# Initialize the generator once
generator = AnswerGenerator()


def generate_answer(question):
    results = retrieve(question, top_k=5)

    if not results:
        return (
            "I couldn't find relevant information in the available documents.",
            results
        )

    answer = generator.generate(question, results)

    return answer, results