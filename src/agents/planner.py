from google import genai
from openai import OpenAI
from langchain.chat_models import init_chat_model
from langgraph.types import Command, Literal
from langgraph.graph import END
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage

from src.models.models import ClarificationModel, PlanningModel
from src.states.states import QueryState, PlanningState
from src.agents.supervisor import supervisor


async def planner(state: QueryState) -> Command[Literal["supervisor", END]]:
    message = f"""Decompose the following query into a list of independent, actionable research steps: {state['query']}
    Provide each step on a seperate line. Don't write anything else.
    
    Always respond in JSON format with these exact fields:
    "steps": [<list of research steps>]
    "brief": <brief description of the research task>
    """

    model = init_chat_model("gpt-5-mini", temperature=0)

    planning_model = model.with_structured_output(PlanningModel).with_retry(
        stop_after_attempt=3
    )

    response = await planning_model.ainvoke([AIMessage(content=message)])

    print("Planner response:")
    print(response.steps)
    print(response.brief)

    return Command(
        goto="search",
        update={
            "steps": response.steps,
            "brief": response.brief,
        },
    )
