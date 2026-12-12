
from pydantic import BaseModel, Field

from schemas.finding import Finding


class BugReport(BaseModel):
    repository_path: str

    overview: str

    total_findings: int = Field(ge=0)

    severity_counts: dict[str, int] = Field(
        default_factory=lambda: {
            "Critical": 0,
            "High": 0,
            "Medium": 0,
            "Low": 0,
        }
    )

    findings: list[Finding] = Field(
        default_factory=list
    )
