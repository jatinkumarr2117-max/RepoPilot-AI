
from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class PatchResponse(BaseModel):
    id: UUID
    finding_id: UUID
    file_path: str
    original_code: str
    proposed_code: str
    status: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
