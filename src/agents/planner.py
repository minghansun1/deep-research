from google import genai
from openai import OpenAI
from langchain.chat_models import init_chat_model
from langgraph.types import Command, Literal
from langgraph.graph import END
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage

from src.models.models import ClarificationModel, PlanningModel
from src.states.states import QueryState, PlanningState
from src.agents.supervisor import supervisor


async def planner(state: PlanningState) -> Command[Literal["supervisor", END]]:
    message = f"""
    Decompose the following query into a list of independent questions which will help you answer the query.
    The answers to these questions should be facts which can be found on the internet, and which you don't already know.
    Don't include clarifying questions, and don't include questions about which you can make reasonable assumptions.
    For each question, make sure that it is specific, clear, and independent, so that it can be researched on its own, without context about any other questions or the original query.
     
    Query: {state['query']}
    Brief: {state['verification_message']}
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
        goto="supervisor",
        update={
            "steps": response.steps,
            "brief": response.brief,
            "notes": [],
            "curr_step": 0,
        },
    )
