import os
from dotenv import load_dotenv

from pydantic import BaseModel, Field

from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import PydanticOutputParser


load_dotenv()

llm = ChatGroq(
    model="openai/gpt-oss-120b",
    temperature=0,
    api_key=os.getenv("GROQ_API_KEY")
)

class AIResponse(BaseModel):
    answer: str = Field(description="Answer to the user's question")
    confidence: float = Field(description="Confidence score between 0 and 1")
    explanation: str = Field(description="Reason supporting the answer")
    confidence: float = Field(ge=0, le=1)

test_response = AIResponse(
    answer="Python is a programming language.",
    confidence=1.5,
    explanation="Python is used for programming."
)

print(test_response)


parser = PydanticOutputParser(
    pydantic_object=AIResponse
)

format_instructions = parser.get_format_instructions()


prompt = ChatPromptTemplate.from_messages([
    ("system", """
    Answer the user's question.
    Return your response in this format:
    {format_instructions}
    """),
    ("human", "{question}")])

prompt= prompt.partial(
    format_instructions=format_instructions
)

chain = prompt | llm | parser
response = chain.invoke({
    "question": "What is Python?"
})

print(response)
print(type(response))


