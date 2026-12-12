
from typing import Literal

from pydantic import BaseModel, Field


class RollbackReport(BaseModel):

    repository_path: str

    rollback_id: str

    status: Literal[
        "rolled_back",
        "blocked",
        "failed",
        "not_found",
    ]

    restored_files: list[str] = Field(default_factory=list)

    errors: list[str] = Field(default_factory=list)

    rollback_completed: bool = False
