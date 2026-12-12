
from pydantic import BaseModel, Field


class GitDiffReport(BaseModel):
    repository_path: str

    base_commit: str | None = None
    current_commit: str | None = None

    has_changes: bool = False

    changed_files: list[str] = Field(default_factory=list)
    added_files: list[str] = Field(default_factory=list)
    modified_files: list[str] = Field(default_factory=list)
    deleted_files: list[str] = Field(default_factory=list)
    renamed_files: list[str] = Field(default_factory=list)

    staged_files: list[str] = Field(default_factory=list)
    unstaged_files: list[str] = Field(default_factory=list)
    untracked_files: list[str] = Field(default_factory=list)

    diff_text: str = ""
    staged_diff_text: str = ""
    unstaged_diff_text: str = ""

    total_changed_files: int = Field(default=0, ge=0)
