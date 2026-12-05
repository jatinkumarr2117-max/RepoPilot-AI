
from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict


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
