from typing import TypedDict
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import MemorySaver

memory = MemorySaver()

class AssistantState(TypedDict):
    query: str
    retrieved_chunks: list
    answer: str
    retry_count: int 

def search_node(state: AssistantState):

    retry_count = state["retry_count"]

    if retry_count < 2:
        chunks = []
    else:
        chunks = [
            "Employees receive 20 annual leaves.",
            "Employees can take up to 20 paid leaves."
        ]

    return {"retrieved_chunks": chunks}


def generate_node(state: AssistantState):
    chunks = state["retrieved_chunks"]

    answer = f"Based on the documents: {chunks}"

    return {"answer": answer}


def rewrite_node(state: AssistantState):
    query = state["query"]
    retry_count = state["retry_count"]

    new_query = "Company annual paid leave policy"

    return {"query": new_query,
            "retry_count": retry_count + 1}


def check_results(state: AssistantState):
    if state["retrieved_chunks"]:
        return "generate"

    elif state["retry_count"] < 2:
        return "rewrite"
    
    else:
        return "no_result"

def no_results_node(state: AssistantState):
    return {
        "answer": "Sorry, no relevant information was found."
    }



graph = StateGraph(AssistantState)

# Register nodes
graph.add_node("search", search_node)
graph.add_node("generate", generate_node)
graph.add_node("rewrite", rewrite_node)
graph.add_node("no_result", no_results_node)


# Connect edges
graph.add_edge(START, "search")

# Conditional routing
graph.add_conditional_edges(
    "search",
    check_results
)

graph.add_edge("generate", END)
graph.add_edge("rewrite", "search")
graph.add_edge("no_result", END)


# Compile
workflow = graph.compile(checkpointer=memory)

config = {
    "configurable": {
        "thread_id": "user_1"
    }
}
state1 = {
    "query": "What is the annual leave policy?",
    "retrieved_chunks": ["Employees get 20 annual leaves."],
    "answer": "",
    "retry_count": 0
}
result1 = workflow.invoke(state1, config=config)
print(result1)
state2 = {
    "query": "Can I carry them forward?",
    "retrieved_chunks": [],
    "answer": "",
    "retry_count": 0
}
result2 = workflow.invoke(state2, config=config)
print(result2)
