import os
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI

from app.ingestion.json_loader import JSONLoader
from app.retrieval.keyword_retriever import KeywordRetriever
from app.generation.answer_generator import AnswerGenerator


def main():
    load_dotenv()

    # Step 1: Initialize LLM
    llm = ChatOpenAI(
        model="deepseek-v4.1-flash",
        base_url="https://opencode.ai/inference/go/openai/v1",
        api_key=os.getenv("OPENCODE_API_KEY"),
        temperature=0,
        extra_headers={
            "x-opencode-session": "ses_langchain_learning_001"
        }
    )

    # Step 2: Initialize AnswerGenerator
    answer_generator = AnswerGenerator(llm)

    # Step 3: Load interview questions
    loader = JSONLoader()
    documents = loader.load("data/questions.json")

    # Step 4: Initialize retriever
    retriever = KeywordRetriever(documents)

    # Step 5: Get interview question
    query = input("Enter your interview question: ")

    # Step 6: Retrieve relevant document
    result = retriever.retrieve(query)

    if not result:
        print("No matching question found.")
        return

    print("\nMatched Question:")
    print(result["question"])

    print("\nRelevant Facts:")
    for fact in result["facts"]:
        print("-", fact)

    # Step 7: Get target role
    role = input("\nEnter target role (go/python/ai): ").strip().lower()

    if role not in ["go", "python", "ai"]:
        print("Invalid role.")
        return

    # Step 8: Generate answer using LLM
    answer = answer_generator.generate(
        question=result["question"],
        role=role,
        facts=result["facts"]
    )

    print("\nGenerated Interview Answer:")
    print(answer)


if __name__ == "__main__":
    main()