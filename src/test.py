import os

from dotenv import load_dotenv
from langgraph.graph import END, START, MessagesState, StateGraph

from agents.planner import planner_node
from states.states import QueryState

load_dotenv()
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")


def mock_llm(state: MessagesState):
    return {"messages": [{"role": "ai", "content": "hello world"}]}


graph = StateGraph(MessagesState, input_schema=QueryState)
graph.add_node(planner_node)
graph.add_edge(START, "planner_node")
graph.add_edge("planner_node", END)
graph = graph.compile()

graph.invoke({"query": "What are the most expensive car brands?"})
