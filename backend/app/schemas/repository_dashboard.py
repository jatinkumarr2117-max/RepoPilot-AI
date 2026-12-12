from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class RecentProjectResponse(BaseModel):
    id: UUID
    name: str
    description: str | None
    status: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class RepositoryDashboardResponse(BaseModel):
    repository_id: UUID
    repository_name: str

    total_projects: int
    total_analyses: int
    completed_analyses: int
    failed_analyses: int
    total_findings: int
    total_patches: int

    recent_projects: list[RecentProjectResponse]