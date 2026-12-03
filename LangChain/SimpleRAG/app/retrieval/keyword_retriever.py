class KeywordRetriever:

    def __init__(self, documents: list[dict]):
        self.documents = documents

    def retrieve(self, query: str) -> dict | None:
        query_words = set(query.lower().split())

        best_match = None
        best_score = 0

        for document in self.documents:
            question = document["question"].lower()
            question_words = set(question.split())

            score = len(query_words.intersection(question_words))

            if score > best_score:
                best_score = score
                best_match = document

        return best_match