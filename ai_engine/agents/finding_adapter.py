
from pathlib import Path

from schemas.finding import Finding
from schemas.code_fix_report import CodeChange


class FindingToCodeChangeAdapter:
    """
    Safely converts a detected Finding into a CodeChange.

    Never invents replacement code.
    Validates finding evidence against the source file.
    """

    def extract_original_code(
        self,
        repository_path: str,
        finding: Finding,
    ) -> str:

        root = Path(repository_path).resolve()

        if not root.exists() or not root.is_dir():
            raise ValueError("Invalid repository directory.")

        relative_path = Path(finding.file_path)

        if relative_path.is_absolute():
            raise ValueError("Absolute file paths are not allowed.")

        target = root / relative_path

        if target.is_symlink():
            raise ValueError("Symbolic links cannot be used.")

        target = target.resolve()

        try:
            target.relative_to(root)
        except ValueError:
            raise ValueError(
                "File path must remain inside the repository."
            )

        if not target.is_file():
            raise FileNotFoundError(
                f"Finding file not found: {finding.file_path}"
            )

        lines = target.read_text(
            encoding="utf-8"
        ).splitlines(keepends=True)

        if finding.start_line < 1:
            raise ValueError("Finding start line must be at least 1.")

        if finding.start_line > finding.end_line:
            raise ValueError("Invalid finding line range.")

        if finding.end_line > len(lines):
            raise ValueError(
                "Finding line range exceeds the file length."
            )

        original_code = "".join(
            lines[finding.start_line - 1:finding.end_line]
        )

        if not original_code.strip():
            raise ValueError(
                "No source code was found in the specified lines."
            )

        # Validate that the finding's evidence matches the source.
        evidence = finding.evidence.strip()

        if not evidence:
            raise ValueError(
                "Finding evidence cannot be empty."
            )

        if evidence not in original_code:
            raise ValueError(
                "Finding evidence does not match the source code."
            )

        return original_code

    def convert(
        self,
        repository_path: str,
        finding: Finding,
        proposed_code: str | None = None,
    ) -> CodeChange | None:

        original_code = self.extract_original_code(
            repository_path,
            finding,
        )

        if proposed_code is None:
            return None

        if not proposed_code.strip():
            raise ValueError(
                "Proposed code cannot be empty."
            )

        if original_code == proposed_code:
            raise ValueError(
                "Proposed code must differ from original code."
            )

        reason = finding.recommendation.strip()

        if not reason:
            raise ValueError(
                "Finding recommendation cannot be empty."
            )

        return CodeChange(
            file_path=finding.file_path,
            original_code=original_code,
            proposed_code=proposed_code,
            reason=reason,
            finding_title=finding.title,
        )
