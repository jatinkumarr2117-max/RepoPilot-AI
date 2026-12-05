
from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class FindingCreate(BaseModel):
    title: str = Field(min_length=3, max_length=255)
    description: str = Field(min_length=5)
    severity: str = "medium"
    category: str = "code_quality"
    file_path: str | None = None
    line_number: int | None = Field(default=None, ge=1)


class FindingResponse(BaseModel):
    id: UUID
    analysis_id: UUID
    title: str
    description: str
    severity: str
    file_path: str | None
    line_number: int | None
    category: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
