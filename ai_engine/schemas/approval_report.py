
from datetime import datetime, timezone
from typing import Literal

from pydantic import BaseModel, Field


class PatchDecision(BaseModel):
    patch_index: int = Field(ge=0)

    decision: Literal["approved", "rejected"]

    reviewer: str = "human"

    comment: str = ""

    patch_id: str = ""

    run_id: str = ""

    created_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )


class ApprovalReport(BaseModel):
    repository_path: str

    status: Literal[
        "pending",
        "partially_reviewed",
        "completed",
    ]

    total_patches: int = Field(ge=0)

    approved_count: int = Field(ge=0)

    rejected_count: int = Field(ge=0)

    pending_count: int = Field(ge=0)

    decisions: list[PatchDecision] = Field(
        default_factory=list
    )

    run_id: str = ""

    human_approval_required: bool = True

    changes_applied: bool = False
