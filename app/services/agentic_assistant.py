import os
import json
from typing import Annotated, TypedDict

from dotenv import load_dotenv

from langchain_core.messages import ToolMessage
from langchain_core.tools import tool
from langchain_groq import ChatGroq

from langgraph.graph import StateGraph, START
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode, tools_condition
#from langgraph.checkpoint.memory import MemorySaver
from langchain.tools import ToolRuntime

from app.services.hybrid_retrieval import hybrid_search
from app.services.reranking_service import rerank_results

from langgraph.checkpoint.redis import RedisSaver

load_dotenv()
api_key=os.getenv('GROQ_API_KEY')


llm = ChatGroq(
    model="openai/gpt-oss-120b",
    api_key=api_key,
    temperature=0
)

redis_url = os.getenv(
    "REDIS_URL",
    "redis://localhost:6379"
)

checkpointer = RedisSaver(redis_url=redis_url)
checkpointer.setup()


@tool
def search_uploaded_documents(query: str, runtime: ToolRuntime):
    """Search uploaded company documents for information related to the user's question."""

    document_id = runtime.state.get("document_id")

    results = hybrid_search(
        query,
        candidate_k=10,
        document_id=document_id
)

    reranked_results = rerank_results(
        query,
        results,
        top_k=3
    )
    return json.dumps(reranked_results)

tools = [search_uploaded_documents]
llm_with_tools = llm.bind_tools(tools)

class AssistantState(TypedDict):
    messages: Annotated[list, add_messages]
    document_id: int | None


def chatbot(state: AssistantState):

    response = llm_with_tools.invoke(state["messages"])

    return {"messages": [response]}


builder = StateGraph(AssistantState)

builder.add_node("chatbot", chatbot)
builder.add_node("tools", ToolNode(tools))


builder.add_edge(START, "chatbot")

builder.add_conditional_edges(
    "chatbot",
    tools_condition
)

builder.add_edge("tools", "chatbot")

graph = builder.compile(checkpointer=checkpointer)



def ask_assistant(query: str, thread_id: str, document_id: int = None):
    result = graph.invoke(
    {
        "messages": [{"role": "user", "content": query}],
        "document_id": document_id
    },
    config={"configurable": {"thread_id": thread_id}}
)
    
    sources = []
    for message in result["messages"]:
        if isinstance(message, ToolMessage):
            retrieved_chunks = json.loads(message.content)
            for chunk in retrieved_chunks:
                source = chunk["metadata"]
                sources.append({
                    "document_id": source["document_id"],
                    "filename": source["filename"],
                    "chunk_number": source["chunk_number"]
                })
    unique_sources = {
    (source["document_id"], source["chunk_number"]): source
    for source in sources}
    sources = list(unique_sources.values())           

    answer = result["messages"][-1].content

    return {
        "answer": answer,
        "sources": sources
    } 



    

if __name__ == "__main__":

    response = ask_assistant(
        query="What is the annual leave policy?",
        thread_id="test_001"
    )

    print(response)