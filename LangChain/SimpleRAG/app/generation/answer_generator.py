from langchain_core.prompts import ChatPromptTemplate


class AnswerGenerator:

    def __init__(self, llm):
        self.llm = llm

        self.prompt = ChatPromptTemplate.from_messages([
            ("system", "You are an interview preparation assistant. Generate answers using only the provided facts."),
            ("human", """
                Question: {question}
                Target role: {role}
                Facts:
                {facts}
            """)
        ])
        self.chain = self.prompt | self.llm

    def generate(self, question: str, role: str, facts: list[str]) -> str:

        response = self.chain.invoke({
            "question": question,
            "role": role,
            "facts": "\n".join(f"- {fact}" for fact in facts)
        })

        return response.content