import os
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate


load_dotenv()
api_key=os.getenv("GROQ_API_KEY")

llm = ChatGroq(
    model="openai/gpt-oss-120b",
    temperature=0,
    groq_api_key=api_key
)


prompt_template = ChatPromptTemplate.from_messages([
    ("system", "You are an enterprise knowledge assistant. Answer only from the provided context."),
    ("human", "Context:\n{context}\n\nQuestion:\n{question}")
])

prompt = prompt_template.invoke({
    "context": "Employees receive 20 annual leave days.",
    "question": "How many annual leave days do employees receive?"
})

response = llm.invoke(prompt)

print(response.content)