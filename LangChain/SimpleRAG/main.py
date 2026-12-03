from app.ingestion.json_loader import JSONLoader


def main():
    loader = JSONLoader()

    questions = loader.load("data/questions.json")

    for question in questions:
        print("id" , question["id"])
        print("question", question["question"])
        print("facts",question["facts"])
        print("--------------------")


if __name__ == "__main__":
    main()