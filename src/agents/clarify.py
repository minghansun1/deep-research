from google import genai
from openai import OpenAI
from langchain.chat_models import init_chat_model
from langgraph.types import Command, Literal, interrupt
from langgraph.graph import END
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage

from src.agents.planner import planner
from src.models.models import ClarificationModel
from src.states.states import QueryState


async def clarification_checker(
    state: QueryState,
) -> Command[Literal["planner", END]]:
    message = f"""The user has provided the following query: {state['query']}
    Before proceeding, think about any clarifying questions to better understand the user's intent. 
    
    If you can make a reasonable assumption about user intent, do it. If the user isn't specific about something, just assume they want the average case.
    
    Only ask for clarification if absolutely necessary to avoid incorrect research.
    
    Always respond in JSON format with these exact fields:
    "need_clarification": boolean,
    "question": "<question to ask the user to clarify the report scope>",
    "verification": "<verification message that we will start research>"

    If you have a clarification question, respond with the following:
    "need_clarification": true,
    "question": <question to ask the user to clarify the report scope>,
    "verification": ""

    If you do not have a clarification question, and can proceed with research, respond with the following:
    "need_clarification": false,
    "question": "",
    "verification": <message confirming the understanding of the user's query. Summarize the main parts of what you understand from the query.>
    """

    model = init_chat_model("gpt-5-mini", temperature=0)
    print(state["query"])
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
            update={"query": response.question},
        )
    else:
        return Command(
            goto="planner",
            update={"verification_message": response.verification_message},
        )


async def clarifier(
    state: QueryState,
) -> Command[Literal["clarification_checker"]]:
    print("Waiting for user clarification...")
    print(state["query"])

    user_input = await interrupt(
        {
            "type": "human",
            "message": state["query"]
            or "Can you please clarify your request?",
        }
    )

    clarification_response = (
        user_input.get("message")
        if isinstance(user_input, dict)
        else str(user_input)
    )

    return Command(
        goto="clarification_checker",
        update={"query": state["query"] + "\n" + clarification_response},
    )
