from langchain_core.documents import Document


# Read the question from record.
# Read the facts from record.
# Combine the question and facts into one text string.
# Put that string into page_content.
# Put the record's id into metadata.


class DocumentConverter:

    def convert(self, record: dict) -> Document:
        question = record["question"]
        facts = record["facts"]

        content = f"Question: {question}\n\nFacts:\n"

        for fact in facts:
            content += f"- {fact}\n"
        return Document(

            page_content=content,
            metadata={
                "id":record["id"]
            }
        )