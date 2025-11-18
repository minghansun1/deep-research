from dotenv import load_dotenv
import os
from tavily import TavilyClient
from langchain.chat_models import init_chat_model

from src.states.states import (
    PlanningState,
    SearchState,
    SupervisorState,
    ReportGenerationState,
)
from langgraph.types import Command, Literal
from langgraph.graph import END
from langchain_core.messages import HumanMessage

from src.models.models import SearchEvaluationModel
import json


async def report_generator(
    state: SupervisorState,
) -> Command[Literal[END]]:
    print("Generating final report...")
    print("STATE: ", state)

    steps = state["steps"]
    step_notes = state.get("step_notes", [])

    steps_formatted = "".join(
        [
            f"Step {i+1}: {step}\nNotes: {note}\n\n"
            for i, (step, note) in enumerate(zip(steps, step_notes))
        ]
    )

    report_prompt = f"""
    Using the following research steps and their corresponding notes, generate a comprehensive report that answers the original query. Even if it's not possible to fully answer the query, provide as much relevant information as you can based on the research conducted, along with a confidence estimate.

    Research Steps and Notes:
    {steps_formatted}

    The report should be well-structured, coherent, and provide clear answers based on the research conducted.
    """

    model = init_chat_model("gpt-5", temperature=0.0)
    response = await model.ainvoke([HumanMessage(content=report_prompt)])

    final_path = os.path.join(os.getcwd(), "final_state.txt")
    try:
        with open(final_path, "w", encoding="utf-8") as fh:
            json.dump(state, fh, indent=2, default=str)
        print(f"Wrote final state to {final_path}")
    except Exception as e:
        print("Failed to write final state:", e)

    return Command(
        goto=END,
        update={
            "final_report": response.content,
        },
    )
