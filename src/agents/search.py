from dotenv import load_dotenv
from tavily import TavilyClient

from src.states.states import PlanningState, SearchState

TAVILLY_API_KEY = load_dotenv("TAVILLY_API_KEY")
client = TavilyClient(TAVILLY_API_KEY)


def search_node(state: PlanningState) -> SearchState:
    for step in state["steps"]:
        print(f"Searching for step: {step}")
