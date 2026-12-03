import os
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI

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

response = llm.invoke("Explain what LangChain is in simple terms.")

print(response.content)