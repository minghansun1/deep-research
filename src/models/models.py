from typing import Optional

from pydantic import BaseModel


class ClarificationModel(BaseModel):
    needs_clarification: bool
    question: Optional[str]
    verification_message: Optional[str]


class PlanningModel(BaseModel):
    steps: list[str]
    brief: str


class SearchEvaluationModel(BaseModel):
    is_sufficient: bool
    rating: int
