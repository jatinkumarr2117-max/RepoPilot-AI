
from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict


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
