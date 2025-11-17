from operator import add
from typing import TypedDict


class QueryState(TypedDict):
    query: str


class PlanningState(TypedDict):
    query: str
    verification_message: str
    brief: str
    steps: list[str]


class SupervisorState(TypedDict):
    brief: str
    steps: list[str]
    curr_step: int
    step_notes: list[str]
    summarized_notes: list[str]


class SearchState(TypedDict):
    steps: list[str]
    search_results: dict[str, list[str]]
    context: dict[str, str]


class ReportGenerationState(TypedDict):
    final_report: str
