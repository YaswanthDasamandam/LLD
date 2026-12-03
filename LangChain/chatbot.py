
import os
from dotenv import load_dotenv

from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.chat_history import InMemoryChatMessageHistory
from langchain_core.runnables.history import RunnableWithMessageHistory

load_dotenv()

llm = ChatOpenAI(
    model="deepseek-v4.1-flash",
    base_url="https://opencode.ai/inference/go/openai/v1",
    api_key=os.getenv("OPENCODE_API_KEY"),
    temperature=0,
    extra_headers={
        "x-opencode-session": "ses_langchain_learning_001"
    }
)

prompt = ChatPromptTemplate.from_messages([
    ("system", "You are a helpful assistant."),
    MessagesPlaceholder(variable_name="history"),
    ("human", "{input}")
])

chain = prompt | llm

# Store separate histories for different sessions
store = {}

def get_session_history(session_id: str):
    if session_id not in store:
        store[session_id] = InMemoryChatMessageHistory()
    return store[session_id]

chatbot = RunnableWithMessageHistory(
    chain,
    get_session_history,
    input_messages_key="input",
    history_messages_key="history",
)

while True:
    user_input = input("You: ")

    if user_input.lower() == "exit":
        break

    response = chatbot.invoke(
        {"input": user_input},
        config={"configurable": {"session_id": "user_1"}}
    )

    print("Assistant:", response.content)
