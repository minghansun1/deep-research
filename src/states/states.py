from typing import TypedDict


class QueryState(TypedDict):
    query: str


class PlanningState(TypedDict):
    query: str
    steps: list[str]


class SearchState(TypedDict):
    steps: list[str]
    search_results: dict[str, list[str]]
    context: dict[str, str]


class DeepResearchState(TypedDict):
    query: str
    results: list[str]
    context: dict[str, str]
    source_urls: list[str]
