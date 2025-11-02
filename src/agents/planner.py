from google import genai

from src.states.states import PlanningState, QueryState


def planner_node(state: QueryState) -> PlanningState:
    client = genai.Client()

    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=f"Decompose the following query into a list of actionable research steps. Each step needs to be independent: {state['query']}\n\nProvide each step on a seperate line. Don't write anything else.",
    )

    res = PlanningState(
        query=state["query"],
        steps=[
            step.strip() for step in response.text.split("\n") if step.strip()
        ],
    )

    print(res)
    return res
