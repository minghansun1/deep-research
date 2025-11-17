# from dotenv import load_dotenv
# import os
# from tavily import TavilyClient
# from openai import OpenAI
# from langchain.chat_models import init_chat_model
# from langchain_core.messages import HumanMessage, AIMessage, SystemMessage

# from src.states.states import PlanningState, SearchState, SupervisorState
# from src.models.models import SearchEvaluationModel
# from langgraph.types import Command, Literal
# from langgraph.graph import END

# from src.agents.supervisor import supervisor

# load_dotenv()
# TAVILY_API_KEY = os.getenv("TAVILY_API_KEY")
# client = TavilyClient(TAVILY_API_KEY)


# async def evaluate_search_result(content: str, step: str) -> bool:
#     evaluation_prompt = f"""
#     Evaluate whether the following search result accomplishes the research step.

#     Research Step: {step}

#     Search Result Content: {content}

#     Always respond in JSON format with these exact fields:
#     "is_sufficient": boolean,

#     Respond with "true" if the search result fully accomplishes the research step, providing accurate and relevant information that directly addresses the requirements of the step.
#     Respond with "false" if the search result does not accomplish the research step, either by being irrelevant, incomplete, or inaccurate in relation to the step's requirements.
#     """

#     model = init_chat_model("gpt-5-nano", temperature=0)
#     clarification_model = model.with_structured_output(
#         SearchEvaluationModel
#     ).with_retry(stop_after_attempt=3)

#     response = await clarification_model.ainvoke(
#         [HumanMessage(content=evaluation_prompt)]
#     )

#     return response.is_sufficient


# async def page_content_filter(content: str) -> str:
#     filtering_prompt = f"""
#     Filter the following content to remove any irrelevant or unimportant information, focusing on key points relevant to research tasks. The data is scraped from a website, so there might be artifacts like navigation menus, ads, or unrelated sections. Make sure to remove those.

#     Content: {content}
#     """

#     model = init_chat_model("gpt-5-nano", temperature=0)
#     response = await model.ainvoke([HumanMessage(content=filtering_prompt)])

#     return response.content


# async def search_worker(
#     state: SearchState,
# ) -> Command[Literal["supervisor", END]]:
#     print("STATE: ", state)
#     print()
#     # Simulate searching for each step

#     curr_step = state["curr_step"]
#     step = state["steps"][curr_step]

#     print(f"Searching for step: {step}")
#     response = client.search(step, num_results=4)
#     urls = []
#     for result in response["results"]:
#         print("RESULT: ", result)
#         urls.append(result["url"])
#         content = result["content"]
#         is_sufficient = await evaluate_search_result(content, step)

#         if is_sufficient:
#             return Command(
#                 goto="supervisor",
#                 update={
#                     "curr_step": curr_step + 1,
#                     "step_notes": state.get("step_notes", []) + [content],
#                 },
#             )

#     for url in urls:
#         response = client.extract(url)
#         content = response["content"]
#         filtered_content = await page_content_filter(content)
#         is_sufficient = await evaluate_search_result(filtered_content, step)

#         if is_sufficient:
#             return Command(
#                 goto="supervisor",
#                 update={
#                     "curr_step": curr_step + 1,
#                     "step_notes": state.get("step_notes", []) + [content],
#                 },
#             )

#     # Update state with search results
#     return Command(
#         goto="supervisor",
#         update={
#             "curr_step": curr_step + 1,
#             "step_notes": state.get("step_notes", []) + ["Nothing found."],
#         },
#     )
