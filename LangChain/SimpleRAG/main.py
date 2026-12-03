from app.ingestion.json_loader import JSONLoader
from app.retrieval.keyword_retriever import KeywordRetriever


def main():
    # Step 1: Load the questions
    loader = JSONLoader()
    documents = loader.load("data/questions.json")

    # Step 2: Initialize retriever
    retriever = KeywordRetriever(documents)

    # Step 3: Get user input
    query = input("Enter your interview question: ")

    # Step 4: Retrieve the best matching question
    result = retriever.retrieve(query)
    

    if result:
        print("\nMatched Question:")
        print(result["question"])
        role = input("Enter target role (go/python/ai): ")

        print("\nRelevant Facts:")
        for fact in result["facts"]:
            print("-", fact)
        answer = result["answers"].get(role.lower())

        if answer:
            print("\nRole-specific answer:")
            print(answer)
        else:
            print("No answer available for this role.")
    else:
        print("No matching question found.")


if __name__ == "__main__":
    main()