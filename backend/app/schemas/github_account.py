
from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class GitHubAccountResponse(BaseModel):
    id: UUID
    user_id: UUID
    github_user_id: int
    github_username: str
    scopes: str | None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
