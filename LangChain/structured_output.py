
import os
from dotenv import load_dotenv

from pydantic import BaseModel, Field

from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import PydanticOutputParser


# Load environment variables
load_dotenv()


# 1. Configure the LLM
llm = ChatOpenAI(
    model="deepseek-v4.1-flash",
    base_url="https://opencode.ai/inference/go/openai/v1",
    api_key=os.getenv("OPENCODE_API_KEY"),
    temperature=0,
    extra_headers={
        "x-opencode-session": "ses_langchain_learning_001"
    }
)


# 2. Define the expected output structure
class ResumeInfo(BaseModel):
    name: str = Field(
        description="Candidate's full name"
    )

    skills: list[str] = Field(
        description="Candidate's technical skills"
    )

    experience_years: int = Field(
        description="Total years of professional experience"
    )

    current_role: str = Field(
        description="Candidate's current or most recent job title"
    )


# 3. Create the output parser
parser = PydanticOutputParser(
    pydantic_object=ResumeInfo
)


# 4. Create the prompt template
prompt = ChatPromptTemplate.from_messages([
    (
        "system",
        """
        Extract candidate information from the resume.

        Return the result in the following format:
        {format_instructions}

        If information is missing, use an appropriate empty value.
        Do not invent information.
        """
    ),
    ("human", "{resume_text}")
])


# 5. Add formatting instructions to the prompt
prompt = prompt.partial(
    format_instructions=parser.get_format_instructions()
)


# 6. Create the chain
chain = prompt | llm | parser


# 7. Sample resume
resume_text = """
John Smith is a Backend Engineer with 4 years of experience.

He works with Python, Go, PostgreSQL, Redis and AWS.
"""


# 8. Execute the chain
result = chain.invoke({
    "resume_text": resume_text
})


# 9. Print the result
print("Complete result:")
print(result)

print("\nIndividual fields:")
print("Name:", result.name)
print("Skills:", result.skills)
print("Experience:", result.experience_years)
print("Current role:", result.current_role)
