
from pydantic import BaseModel, Field


class GitRepositoryReport(BaseModel):
    repository_path: str
    is_git_repository: bool = True

    current_branch: str | None = None
    current_commit: str | None = None

    is_dirty: bool = False
    has_uncommitted_changes: bool = False

    modified_files: list[str] = Field(default_factory=list)
    added_files: list[str] = Field(default_factory=list)
    deleted_files: list[str] = Field(default_factory=list)
    renamed_files: list[str] = Field(default_factory=list)
    untracked_files: list[str] = Field(default_factory=list)

    staged_files: list[str] = Field(default_factory=list)
    unstaged_files: list[str] = Field(default_factory=list)
