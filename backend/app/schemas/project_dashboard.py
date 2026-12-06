
from datetime import datetime
from uuid import UUID

from pydantic import BaseModel


class RecentAnalysisResponse(BaseModel):
    id: UUID
    project_id: UUID
    status: str
    summary: str | None
    started_at: datetime | None
    completed_at: datetime | None
    created_at: datetime


class ProjectDashboardResponse(BaseModel):
    project_id: UUID
    name: str
    description: str | None
    status: str
    created_at: datetime

    total_analyses: int
    completed_analyses: int
    failed_analyses: int

    total_findings: int
    total_patches: int

    recent_analyses: list[RecentAnalysisResponse]
