
from typing import Literal
from pydantic import BaseModel, Field


class Finding(BaseModel):
    title: str = Field(
        description="Short title describing the detected issue"
    )

    description: str = Field(
        description="Detailed explanation of the issue"
    )

    language: str

    file_path: str

    start_line: int = Field(ge=1)

    end_line: int = Field(ge=1)

    severity: Literal[
        "Low",
        "Medium",
        "High",
        "Critical"
    ]

    evidence: str = Field(
        description="Code evidence supporting the finding"
    )

    recommendation: str = Field(
        description="Suggested way to fix the issue"
    )

    confidence: float = Field(ge=0.0, le=1.0)



class AnalysisResult(BaseModel):
    repository_path: str

    total_files_discovered: int = Field(ge=0)

    total_files_analyzed: int = Field(ge=0)

    total_files_skipped: int = Field(ge=0)

    findings: list[Finding] = Field(default_factory=list)
