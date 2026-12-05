
from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, HttpUrl


class RepositoryCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)

    repository_url: HttpUrl

    provider: str = Field(default="github", max_length=30)

    default_branch: str = Field(
        default="main",
        min_length=1,
        max_length=100,
    )


class RepositoryResponse(BaseModel):
    id: UUID
    owner_id: UUID
    name: str
    repository_url: str
    provider: str
    default_branch: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
