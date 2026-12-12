import os

from difflib import unified_diff
from pathlib import Path

from schemas.finding import Finding
from schemas.code_fix_report import (
    CodeChange,
    CodeFixReport,
    PatchProposal,
)

from agents.finding_adapter import FindingToCodeChangeAdapter


class CodeFixAgent:

    def __init__(
        self,
        finding_adapter=None,
        llm_client=None,
        enable_llm=None,
    ):

        self.finding_adapter = (
            finding_adapter or FindingToCodeChangeAdapter()
        )

        if enable_llm is None:
            enable_llm = (
                os.getenv("REPOPILOT_ENABLE_LLM", "false").lower()
                == "true"
            )

        self.enable_llm = enable_llm

        self.llm_client = llm_client

        if self.enable_llm and self.llm_client is None:
            from llm.ollama_client import OllamaCodeClient

            self.llm_client = OllamaCodeClient()

    def prepare_fixes(
        self,
        repository_path: str,
        changes: list[CodeChange | Finding],
    ) -> CodeFixReport:

        root = Path(repository_path).resolve()

        if not root.exists():
            raise FileNotFoundError(
                f"Repository not found: {root}"
            )

        if not root.is_dir():
            raise NotADirectoryError(
                f"Not a directory: {root}"
            )

        if not changes:
            return CodeFixReport(
                repository_path=str(root),
                total_changes=0,
                patches=[],
                pending_findings=[],
                status="no_changes",
            )

        patches = []
        pending_findings = []

        for change in changes:

            if isinstance(change, Finding):

                # Validate source code before asking the LLM.
                original_code = (
                    self.finding_adapter.extract_original_code(
                        repository_path=str(root),
                        finding=change,
                    )
                )

                if not self.enable_llm:
                    pending_findings.append(change)
                    continue

                try:
                    proposed_code = self.llm_client.generate_fix(
                        file_path=change.file_path,
                        original_code=original_code,
                        finding_title=change.title,
                        finding_description=change.description,
                        recommendation=change.recommendation,
                    )

                    converted_change = (
                        self.finding_adapter.convert(
                            repository_path=str(root),
                            finding=change,
                            proposed_code=proposed_code,
                        )
                    )

                    if converted_change is None:
                        pending_findings.append(change)
                        continue

                    change = converted_change

                except Exception:
                    # Failed AI generation must never create a patch.
                    pending_findings.append(change)
                    continue

            elif not isinstance(change, CodeChange):
                raise TypeError(
                    "Changes must be Finding or CodeChange objects."
                )

            relative_path = Path(change.file_path)

            if relative_path.is_absolute():
                raise ValueError(
                    "Absolute file paths are not allowed."
                )

            target = (root / relative_path).resolve()

            try:
                target.relative_to(root)
            except ValueError:
                raise ValueError(
                    "File path must remain inside the repository."
                )

            if target.is_symlink():
                raise ValueError(
                    "Symbolic links cannot be used as patch targets."
                )

            if not target.is_file():
                raise FileNotFoundError(
                    f"Target file not found: {change.file_path}"
                )

            original_content = target.read_text(
                encoding="utf-8"
            )

            occurrences = original_content.count(
                change.original_code
            )

            if occurrences == 0:
                raise ValueError(
                    f"Original code not found in {change.file_path}."
                )

            if occurrences > 1:
                raise ValueError(
                    f"Original code is ambiguous in {change.file_path}."
                )

            if change.original_code == change.proposed_code:
                raise ValueError(
                    "Proposed code must differ from original code."
                )

            proposed_content = original_content.replace(
                change.original_code,
                change.proposed_code,
                1,
            )

            diff = "".join(
                unified_diff(
                    original_content.splitlines(keepends=True),
                    proposed_content.splitlines(keepends=True),
                    fromfile=f"a/{change.file_path}",
                    tofile=f"b/{change.file_path}",
                )
            )

            patches.append(
                PatchProposal(
                    file_path=change.file_path,
                    finding_title=change.finding_title,
                    reason=change.reason,
                    original_code=change.original_code,
                    proposed_code=change.proposed_code,
                    diff=diff,
                )
            )

        if patches:
            status = "ready_for_review"
        elif pending_findings:
            status = "awaiting_fix_generation"
        else:
            status = "no_changes"

        return CodeFixReport(
            repository_path=str(root),
            total_changes=len(patches),
            patches=patches,
            pending_findings=pending_findings,
            status=status,
        )