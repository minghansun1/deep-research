import os
import asyncio

from dotenv import load_dotenv
from langgraph.graph import END, START, MessagesState, StateGraph

from src.agents.planner import planner
from src.agents.clarifier import clarifier
from src.agents.supervisor import supervisor
from src.states.states import QueryState

load_dotenv()
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
TAVILY_API_KEY = os.getenv("TAVILY_API_KEY")

graph = StateGraph(MessagesState, input_schema=QueryState)
graph.add_node(clarifier)
graph.add_node(planner)
graph.add_node(supervisor)
graph.add_edge(START, "clarifier")
graph.add_edge("supervisor", END)
graph = graph.compile()


async def main():
    result = await graph.ainvoke(
        {
            "query": "What are the most expensive car brands? Consider the average price of all cars for that brand. Assume all cars are new, and use MSRP. Only consider cars in the US."
        }
    )
    print(result)


if __name__ == "__main__":
    asyncio.run(main())
