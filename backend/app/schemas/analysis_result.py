
from pydantic import BaseModel, Field


class FindingResult(BaseModel):
    title: str = Field(
        min_length=1,
        max_length=255,
    )

    description: str = Field(
        min_length=1,
    )

    severity: str = Field(
        min_length=1,
        max_length=30,
    )

    category: str = Field(
        min_length=1,
        max_length=100,
    )

    file_path: str | None = Field(
        default=None,
        max_length=500,
    )

    line_number: int | None = Field(
        default=None,
        ge=1,
    )


class AnalysisResultCreate(BaseModel):
    summary: str = Field(
        min_length=1,
    )

    findings: list[FindingResult] = Field(
        default_factory=list,
    )
