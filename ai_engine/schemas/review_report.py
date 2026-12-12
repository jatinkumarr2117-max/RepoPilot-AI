
from typing import Literal

from pydantic import BaseModel, Field


class ReviewIssue(BaseModel):
    category: str
    severity: Literal["low", "medium", "high", "critical"]
    description: str
    recommendation: str


class ReviewReport(BaseModel):
    status: Literal[
        "ready_for_human_review",
        "needs_changes",
        "blocked"
    ]

    summary: str
    issues: list[ReviewIssue] = Field(default_factory=list)
    recommendations: list[str] = Field(default_factory=list)

    tests_passed: bool
    human_approval_required: bool = True
