
from datetime import datetime
from uuid import UUID

from pydantic import BaseModel


class AnalysisSummaryResponse(BaseModel):
    analysis_id: UUID
    project_id: UUID

    status: str
    summary: str | None

    started_at: datetime | None
    completed_at: datetime | None
    created_at: datetime

    total_findings: int
    findings_by_severity: dict[str, int]
    total_patches: int
