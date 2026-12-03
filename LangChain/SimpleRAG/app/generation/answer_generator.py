from langchain_core.prompts import ChatPromptTemplate


class AnswerGenerator:

    def __init__(self, llm):
        self.llm = llm

        self.prompt = ChatPromptTemplate.from_messages([
            ("system", """
                    Adapt the answer to the target role.

                    For Go:
                    Emphasize backend architecture, concurrency, APIs,
                    performance, and reliability only when supported by the facts.

                    For Python:
                    Emphasize Python development, data processing,
                    and integrations only when supported by the facts.

                    For AI:
                    Emphasize LLMs, RAG, retrieval, embeddings,
                    and information extraction when supported by the facts.

                    If the provided facts do not contain role-specific experience,
                    do not invent it. Present the transferable experience honestly.
                    - Never explain how you are adapting the answer to the target role.
                    - Never use phrases such as:
                    "The most transferable parts are..."
                    "For this role..."
                    "I should be clear, though..."
                    - Write the answer directly as if the candidate is speaking
                    to the interviewer.
                    - Do not include commentary about the prompt, role adaptation,
                    or limitations of the generated response.
                    - Do not infer implementation details from general facts.
                    - Do not invent technical decisions, optimizations, or outcomes.
                    - You may explain the significance of provided facts,
                    but distinguish explanation from actual implementation.
                    - Preserve the candidate's original experience faithfully.
                    """),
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