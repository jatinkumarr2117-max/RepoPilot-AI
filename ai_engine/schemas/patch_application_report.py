
from typing import Literal

from pydantic import BaseModel, Field


class PatchApplicationReport(BaseModel):

    repository_path: str

    status: Literal[
        "no_changes",
        "applied",
        "failed",
        "blocked",
    ]

    total_patches: int = Field(ge=0)
    approved_patches: int = Field(ge=0)
    applied_patches: int = Field(ge=0)
    skipped_patches: int = Field(ge=0)

    applied_files: list[str] = Field(default_factory=list)
    errors: list[str] = Field(default_factory=list)

    safety_check_passed: bool = False
    blocked_files: list[str] = Field(default_factory=list)

    changes_applied: bool = False

    rollback_id: str | None = None
