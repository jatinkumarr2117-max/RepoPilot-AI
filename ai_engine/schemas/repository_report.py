
from pydantic import BaseModel, Field

from schemas.finding import Finding


class RepositoryFile(BaseModel):
    path: str
    language: str
    size_bytes: int = Field(ge=0)


class RepositoryReport(BaseModel):
    repository_path: str

    overview: str

    total_source_files: int = Field(ge=0)
    total_files_analyzed: int = Field(ge=0)
    total_files_skipped: int = Field(ge=0)

    languages_detected: dict[str, int] = Field(
        default_factory=dict
    )

    files: list[RepositoryFile] = Field(
        default_factory=list
    )

    findings: list[Finding] = Field(
        default_factory=list
    )
