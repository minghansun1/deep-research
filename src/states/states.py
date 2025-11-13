from operator import add
from typing import TypedDict


class QueryState(TypedDict):
    query: str


class PlanningState(TypedDict):
    query: str
    brief: str
    steps: list[str]
    notes: list[str]


class SupervisorState(TypedDict):
    brief: str
    steps: list[str]
    curr_step: int
    notes: list[str]
    summarized_notes: list[str]


class SearchState(TypedDict):
    steps: list[str]
    search_results: dict[str, list[str]]
    context: dict[str, str]


class DeepResearchState(TypedDict):
    query: str
    results: list[str]
    context: dict[str, str]
    source_urls: list[str]


class SummaryState(TypedDict):
    compressed_results: str
    raw_results: list[str, add]
