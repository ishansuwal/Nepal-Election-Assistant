
import os
from dotenv import load_dotenv
from groq import Groq

from src.generation.prompts import build_prompt


load_dotenv()

MODEL_NAME = "openai/gpt-oss-20b"


class AnswerGenerator:

    def __init__(self):

        api_key = os.getenv("GROQ_API_KEY")

        if not api_key:
            raise ValueError(
                "GROQ_API_KEY not found in .env file"
            )

        self.client = Groq(api_key=api_key)

    def generate(self, question, results):

        prompt = build_prompt(question, results)

        response = self.client.chat.completions.create(
            model=MODEL_NAME,
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are a factual assistant that answers "
                        "questions using only the supplied documents. "
                        "Be concise, organized, and avoid repetition. "
                        "Never invent facts or citations."
                    )
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            temperature=0.1,
            max_completion_tokens=2500
        )

        choice = response.choices[0]

        answer = choice.message.content

        if not answer:
            raise ValueError("The language model returned an empty answer.")

        # Check whether generation stopped because of the token limit
        if choice.finish_reason == "length":

            print(
                "\nWARNING: The answer was truncated "
                "because it reached the output token limit."
            )

            answer += (
                "\n\n*Note: This answer may be incomplete "
                "because the generation limit was reached.*"
            )

        print("\nGeneration finish reason:", choice.finish_reason)

        return answer
