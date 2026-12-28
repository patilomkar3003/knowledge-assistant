import os
from dotenv import load_dotenv
from typing import Annotated
from typing_extensions import TypedDict

from langchain_groq import ChatGroq
from langchain_core.tools import tool

from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode, tools_condition

from app.services.hybrid_retrieval import hybrid_search

# 1. Load API key
load_dotenv()
api_key = os.getenv("GROQ_API_KEY")


# 2. Initialize LLM
llm = ChatGroq(
    model="openai/gpt-oss-120b",
    api_key=api_key,
    temperature=0
)


# 3. Create custom tool
@tool
def multiply_nums(a: int, b: int) -> int:
    """Multiply the given two numbers."""
    return a * b

@tool
def add_numbers(a: int, b: int) -> int:
    """Add two numbers."""
    return a + b

@tool
def search_documents(query: str) -> str:
    """Search uploaded documents and retrieve relevant information for a given query."""

    results = hybrid_search(query, candidate_k=5)

    if not results:
        return "No relevant information found in the uploaded documents."

    retrieved_context = ""

    for result in results:
        retrieved_context += (
            f"\nSource: {result['metadata']['filename']}\n"
            f"Content: {result['text']}\n"
        )

    return retrieved_context


tools = [multiply_nums,add_numbers,search_documents]

# 4. Bind tools to LLM
llm_with_tools = llm.bind_tools(tools)

# 5. Define graph State
class State(TypedDict):
    messages: Annotated[list, add_messages]

# 6. Define chatbot node
def chatbot(state: State):
    messages = [
        (
            "system",
            """You are a Knowledge Assistant.
            For questions about information in uploaded documents,
            always use the search_documents tool.
            Answer using the retrieved document content.
            If the documents do not contain the answer,
            clearly say that the information was not found."""
        )
    ] + state["messages"]

    response = llm_with_tools.invoke(messages)

    return {"messages": [response]}


# 7. Create StateGraph
builder = StateGraph(State)

builder.add_node("chatbot", chatbot)
builder.add_node("tools", ToolNode(tools))


# 8. Define graph flow
builder.add_edge(START, "chatbot")

builder.add_conditional_edges(
    "chatbot",
    tools_condition
)

builder.add_edge("tools", "chatbot")


# 9. Compile graph
graph = builder.compile()


# 10. Execute graph
result = graph.invoke({
    "messages": ["add 100 and 120"]
})

for message in result["messages"]:

    if hasattr(message, "tool_calls") and message.tool_calls:
        for tool_call in message.tool_calls:
            print("Selected Tool:", tool_call["name"])
            print("Arguments:", tool_call["args"])

# 11. Display final answer
print(result["messages"][-1].content)
