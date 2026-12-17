from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_groq import ChatGroq

import os
from dotenv import load_dotenv

load_dotenv()

groq_api_key = os.getenv("GROQ_API_KEY")

llm = ChatGroq(
    model="openai/gpt-oss-120b",
    temperature=0,
    api_key=groq_api_key
)

prompt = ChatPromptTemplate.from_template(
    "Explain {topic} in simple terms with one example."
)
output_parser = StrOutputParser()

chain = prompt | llm | output_parser
response = chain.invoke({"topic": "Python"})
print(type(response))

