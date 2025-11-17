import os

from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langchain_core.messages import HumanMessage
from langgraph.graph import END
from langgraph.types import Command, Literal
from tavily import TavilyClient

from src.models.models import SearchEvaluationModel
from src.states.states import SupervisorState

load_dotenv()
TAVILY_API_KEY = os.getenv("TAVILY_API_KEY")
client = TavilyClient(TAVILY_API_KEY)

max_tokens = 272000


def supervisor(
    state: SupervisorState,
) -> Command[Literal["search_worker", END]]:
    print("STATE: ", state)
    print()
    curr_step = state["curr_step"]

    if curr_step >= len(state["steps"]):
        print("All steps completed. Generating report...")
        print("STATE: ", state)
        return Command(
            goto="report_generator",
            update={},
        )
    else:
        return Command(
            goto="search_worker",
            update={},
        )


async def rewrite_question(step: str, steps: list[str], brief: str) -> str:
    steps_str = "".join([f"- {s}\n" for s in steps])
    rewriting_prompt = f"""
    Rewrite the following research step to make it include the context of the other steps and the brief.
    Anything in the current step which depends on context of other steps or the prompt needs to be added.

    Research Step: {step}

    Overall Research Steps:
    {steps_str}

    Research Brief: {brief}

    The rewritten question should be clear, specific, and focused on obtaining precise information that directly addresses the research step. It should be optimized for search engines to yield the most relevant and accurate results.
    Always respond with just the rewritten question and nothing else.

    For example, if the brief is about car brands, and the step is "Which brands are sub-brands or separate marques in the U.S. market (for example Lexus vs Toyota, Genesis vs Hyundai), and should each be treated as a distinct brand when computing average MSRP?", rewrite the question to start with "which car brands..."
    
    Keep the question short. Under 400 characters.
    """

    model = init_chat_model("gpt-5-mini", temperature=0)
    response = await model.ainvoke([HumanMessage(content=rewriting_prompt)])

    return response.content


async def evaluate_search_result(content: str, step: str) -> bool:
    evaluation_prompt = f"""
    Evaluate whether the following search result accomplishes the research step.

    Research Step: {step}

    Search Result Content: {content}

    Always respond in JSON format with these exact fields:
    "is_sufficient": boolean,
    "rating": <A rating from 1 to 10 of how well the content meets the research step>,

    Respond with "true" if the search result fully accomplishes the research step, providing accurate and relevant information that directly addresses the requirements of the step.
    Respond with "false" if the search result does not accomplish the research step, either by being irrelevant, incomplete, or inaccurate in relation to the step's requirements.
    """

    model = init_chat_model("gpt-5-mini", temperature=0)
    clarification_model = model.with_structured_output(
        SearchEvaluationModel
    ).with_retry(stop_after_attempt=3)

    response = await clarification_model.ainvoke(
        [HumanMessage(content=evaluation_prompt)]
    )

    return response


async def page_content_filter(content: str, step: str) -> str:
    filtering_prompt = f"""
    Filter the following content to remove any irrelevant or unimportant information, focusing on key points relevant to the research question at hand. The data is scraped from a website, so there might be artifacts like navigation menus, ads, or unrelated sections. Make sure to remove those.
    Your response should only include the filtered, relevant content. Don't write anything else.

    Research Question: {step}
    Content: {content}
    """

    model = init_chat_model("gpt-5-mini", temperature=0)
    response = await model.ainvoke([HumanMessage(content=filtering_prompt)])

    return response.content


async def search_worker(
    state: SupervisorState,
) -> Command[Literal["supervisor", END]]:
    print("STATE: ", state)
    print()
    # Simulate searching for each step

    curr_step = state["curr_step"]
    step = state["steps"][curr_step]

    rewritten_step = await rewrite_question(
        step, state["steps"], state["brief"]
    )

    if len(rewritten_step) > 400:
        rewritten_step = rewritten_step[:397] + "..."

    print(f"Searching for step: {rewritten_step}")
    response = client.search(rewritten_step, max_results=1)
    urls = []
    best_rating = 0
    best_content = ""
    for result in response["results"]:
        print("RESULT: ", result)
        urls.append(result["url"])
        content = result["content"]
        evaluation = await evaluate_search_result(content, step)
        is_sufficient = evaluation.is_sufficient
        rating = evaluation.rating

        if is_sufficient:
            print("Sufficient content found from search result.")
            return Command(
                goto="supervisor",
                update={
                    "curr_step": curr_step + 1,
                    "step_notes": state.get("step_notes", []) + [content],
                },
            )
        else:
            if rating > best_rating:
                best_rating = rating
                best_content = content

    response = client.extract(urls)
    for result in response["results"]:
        content = result["raw_content"][:max_tokens]
        filtered_content = await page_content_filter(content, step)
        print("FILTERED CONTENT: ", filtered_content)
        evaluation = await evaluate_search_result(filtered_content, step)
        is_sufficient = evaluation.is_sufficient
        rating = evaluation.rating

        if is_sufficient:
            print("Sufficient content found from extracted page.")
            return Command(
                goto="supervisor",
                update={
                    "curr_step": curr_step + 1,
                    "step_notes": state.get("step_notes", []) + [content],
                },
            )
        else:
            if rating > best_rating:
                best_rating = rating
                best_content = filtered_content

    # Update state with search results
    print("Nothing sufficient found for this step."),
    return Command(
        goto="supervisor",
        update={
            "curr_step": curr_step + 1,
            "step_notes": state.get("step_notes", [])
            + [
                f"No exact answer found, but content with best rating is: {best_rating}:\n{best_content}"
            ],
        },
    )
