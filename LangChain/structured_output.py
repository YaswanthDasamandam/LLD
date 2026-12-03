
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
# class ResumeInfo(BaseModel):
#     name: str = Field(
#         description="Candidate's full name"
#     )

#     skills: list[str] = Field(
#         description="Candidate's technical skills"
#     )

#     experience_years: int = Field(
#         description="Total years of professional experience"
#     )

#     current_role: str = Field(
#         description="Candidate's current or most recent job title"
#     )
#   Testing by changing default type. 
class ResumeInfo(BaseModel):
    name: str = Field(description="Candidate's full name")

    skills: list[str] = Field(
        default_factory=list,
        description="Only skills explicitly mentioned in the resume"
    )

    experience_years: int | None = Field(
        default=None,
        description="Total professional experience in years. Use null if unknown."
    )

    current_role: str | None = Field(
        default=None,
        description="Current or most recent job title. Use null if unknown."
    )


# 3. Create the output parser
parser = PydanticOutputParser(
    pydantic_object=ResumeInfo
)

prompt = """
        Extract candidate information from the resume.

        Return the result in the following format:
        {format_instructions}

        If information is missing, use an appropriate empty value.
        Do not invent information.
        """
# Strengthening the prompt 

prompt1 = """
Extract candidate information from the resume.

Return the result in the following format:
{format_instructions}

Rules:
1. Extract only information explicitly stated in the resume.
2. Never guess or infer missing information.
3. If experience_years is not mentioned, return null.
4. If a skill is not mentioned, do not include it.
5. If a field is unknown, use null or an empty list as appropriate.
"""


# 4. Create the prompt template
prompt = ChatPromptTemplate.from_messages([
    (
        "system",
        prompt1  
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
John Smith is a Backend Engineer.

He works with Python, Go, PostgreSQL, Redis and AWS.
"""

formatted_prompt = prompt.invoke({
    "resume_text": resume_text
})

print("\n===== PROMPT SENT TO LLM =====")
print(formatted_prompt)
print("==============================\n")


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
