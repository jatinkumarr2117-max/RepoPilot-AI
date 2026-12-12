
from typing import Literal

from pydantic import BaseModel, Field


class GitSafetyReport(BaseModel):
    repository_path: str

    status: Literal["safe", "blocked"]

    can_apply_patches: bool

    reason: str

    protected_files: list[str] = Field(default_factory=list)

    conflicting_files: list[str] = Field(default_factory=list)

    untracked_files: list[str] = Field(default_factory=list)

    human_confirmation_required: bool = True
