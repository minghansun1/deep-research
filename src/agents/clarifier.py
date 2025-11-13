from google import genai
from openai import OpenAI
from langchain.chat_models import init_chat_model
from langgraph.types import Command, Literal
from langgraph.graph import END
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage

from src.agents.planner import planner
from src.models.models import ClarificationModel
from src.states.states import QueryState


async def clarifier(state: QueryState) -> Command[Literal["planner", END]]:
    message = f"""The user has provided the following query: {state['query']}
    Before proceeding, ask any clarifying questions to better understand the user's intent.
    
    Always respond in JSON format with these exact fields:
    "need_clarification": boolean,
    "question": "<question to ask the user to clarify the report scope>",
    "verification": "<verification message that we will start research>"

    If you have a clarification question, respond with the following:
    "need_clarification": true,
    "question": <question to ask the user to clarify the report scope>,
    "verification": ""

    If you do not have a clarification question, and can proceed with research, respond with the following:
    "need_clarification": true,
    "question": "",
    "verification": <message confirming the understanding of the user's query. Summarize the main parts of what you understand from the query.>
    """

    model = init_chat_model("gpt-5-mini", temperature=0)

    clarification_model = model.with_structured_output(
        ClarificationModel
    ).with_retry(stop_after_attempt=3)

    response = await clarification_model.ainvoke(
        [HumanMessage(content=message)]
    )

    print("Clarifier response:")
    print(response.needs_clarification)
    print(response.question)
    print(response.verification_message)

    if response.needs_clarification:
        print("Asking for clarification...")
        return Command(
            goto=END,
            update={"question": response.question},
        )
    else:
        return Command(
            goto="planner",
            update={"verification_message": response.verification},
        )
