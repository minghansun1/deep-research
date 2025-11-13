from dotenv import load_dotenv
import os
from tavily import TavilyClient

from src.states.states import PlanningState, SearchState

load_dotenv()
TAVILY_API_KEY = os.getenv("TAVILY_API_KEY")
client = TavilyClient(TAVILY_API_KEY)


def supervisor(state: PlanningState) -> SearchState:
    for step in state["steps"]:
        print(f"Searching for step: {step}")
        results = client.search(step, num_results=4)
        for result in results:
            url = result["url"]
