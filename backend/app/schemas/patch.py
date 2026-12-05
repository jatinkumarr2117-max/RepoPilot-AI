
from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class PatchCreate(BaseModel):
    file_path: str = Field(min_length=1, max_length=500)
    original_code: str = Field(min_length=1)
    proposed_code: str = Field(min_length=1)


class PatchResponse(BaseModel):
    id: UUID
    finding_id: UUID
    file_path: str
    original_code: str
    proposed_code: str
    status: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
