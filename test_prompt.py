from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate

load_dotenv()

llm = ChatGroq(
    model="openai/gpt-oss-120b",
    temperature=0
)
prompt_template = ChatPromptTemplate.from_messages([
    ("system", "You are an enterprise knowledge assistant. Answer only using the provided context. If the answer is not available in the context, clearly say you don't have enough information."),
    ("human", "Context:\n{context}\n\nQuestion:\n{question}")
])

prompt = prompt_template.invoke({
    "context": "Employees receive 20 annual leave days per year.",
    "question": "What is the company's maternity leave policy?"
})

response = llm.invoke(prompt)

print(response.content)