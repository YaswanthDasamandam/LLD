
import os
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage, HumanMessage, AIMessage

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

# Conversation history
messages = [
    SystemMessage(
        content="You are a helpful assistant. Answer clearly and concisely."
    )
]

print("Chatbot started! Type 'exit' to quit.\n")

while True:
    user_input = input("You: ")

    if user_input.lower() == "exit":
        break

    # Add user's message
    messages.append(HumanMessage(content=user_input))

    # Send complete conversation to the LLM
    response = llm.invoke(messages)

    # Store assistant's response
    messages.append(AIMessage(content=response.content))

    print(f"Assistant: {response.content}\n")
