
from pydantic import BaseModel, Field

from schemas.finding import Finding


class CodeChange(BaseModel):
    file_path: str

    original_code: str = Field(
        min_length=1
    )

    proposed_code: str

    reason: str = Field(
        min_length=1
    )

    finding_title: str = ""


class PatchProposal(BaseModel):
    file_path: str

    finding_title: str

    reason: str

    original_code: str

    proposed_code: str

    diff: str


class CodeFixReport(BaseModel):
    repository_path: str

    total_changes: int = Field(ge=0)

    patches: list[PatchProposal] = Field(
        default_factory=list
    )

    pending_findings: list[Finding] = Field(
        default_factory=list
    )

    status: str = "ready_for_review"
