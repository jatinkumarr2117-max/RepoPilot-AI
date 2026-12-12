from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class GitHubRepositoryResponse(BaseModel):
    github_repository_id: int
    name: str
    full_name: str
    description: str | None = None
    private: bool
    html_url: str
    default_branch: str
    updated_at: datetime | None = None


class GitHubRepositoryListResponse(BaseModel):
    total: int = Field(ge=0)
    repositories: list[GitHubRepositoryResponse] = Field(
        default_factory=list
    )
    synced_at: datetime | None = None
    sync_limit: int = 500

    model_config = ConfigDict(from_attributes=True)