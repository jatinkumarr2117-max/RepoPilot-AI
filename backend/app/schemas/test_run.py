
from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class TestRunCreate(BaseModel):
    status: Literal[
        "pending",
        "running",
        "passed",
        "failed",
    ] = "pending"

    total_tests: int = Field(default=0, ge=0)
    passed_tests: int = Field(default=0, ge=0)
    failed_tests: int = Field(default=0, ge=0)
    output: str | None = None


class TestRunResponse(BaseModel):
    id: UUID
    patch_id: UUID
    status: str
    total_tests: int
    passed_tests: int
    failed_tests: int
    output: str | None
    started_at: datetime | None
    completed_at: datetime | None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
