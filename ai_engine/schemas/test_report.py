
from typing import Literal

from pydantic import BaseModel, Field


class TestReport(BaseModel):
    __test__ = False

    repository_path: str

    total_patch_files: int = Field(ge=0)

    discovered_test_files: list[str] = Field(
        default_factory=list
    )

    selected_test_files: list[str] = Field(
        default_factory=list
    )

    suggested_commands: list[str] = Field(
        default_factory=list
    )

    execution_status: Literal["not_executed"] = "not_executed"

    message: str
