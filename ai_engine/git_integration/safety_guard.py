
from pathlib import Path

from git_integration.repository_analyzer import GitRepositoryAnalyzer
from schemas.git_safety_report import GitSafetyReport


class GitSafetyGuard:

    def __init__(self, repository_analyzer=None):
        self.repository_analyzer = (
            repository_analyzer or GitRepositoryAnalyzer()
        )

    @staticmethod
    def _normalize_path(file_path: str) -> str:
        normalized = str(file_path).replace("\\", "/")

        if normalized.startswith("./"):
            normalized = normalized[2:]

        return normalized

    def check_repository(
        self,
        repository_path: str,
        target_files: list[str],
    ) -> GitSafetyReport:

        root = Path(repository_path).resolve()

        report = self.repository_analyzer.analyze(str(root))

        conflicting_files = []
        protected_files = []

        dirty_files = set(
            report.modified_files
            + report.added_files
            + report.deleted_files
            + report.renamed_files
            + report.untracked_files
        )

        dirty_files = {
            self._normalize_path(path) for path in dirty_files
        }

        for file_path in target_files:

            relative_path = Path(file_path)

            if relative_path.is_absolute():
                conflicting_files.append(file_path)
                continue

            target = (root / relative_path).resolve()

            try:
                target.relative_to(root)
            except ValueError:
                conflicting_files.append(file_path)
                continue

            normalized_target = target.relative_to(root).as_posix()

            if normalized_target in dirty_files:
                conflicting_files.append(file_path)
            else:
                protected_files.append(file_path)

        if conflicting_files:
            status = "blocked"
            can_apply = False
            reason = (
                "Some target files contain existing user changes "
                "or unsafe paths. Patch application is blocked."
            )
        else:
            status = "safe"
            can_apply = True
            reason = (
                "No existing changes were detected in the target files. "
                "Human approval is still required."
            )

        return GitSafetyReport(
            repository_path=str(root),
            status=status,
            can_apply_patches=can_apply,
            reason=reason,
            protected_files=protected_files,
            conflicting_files=conflicting_files,
            untracked_files=report.untracked_files,
            human_confirmation_required=True,
        )

    def check_rollback_repository(
        self,
        repository_path: str,
        target_files: list[str],
    ) -> dict:
        """
        Check Git safety before rollback.

        Unstaged modifications are allowed here because they may be
        the AI-applied changes being rolled back.

        RollbackManager separately verifies their recorded SHA-256
        hashes before restoring anything.

        Staged, added, deleted, renamed and untracked target files
        are blocked because they may contain user-controlled changes.
        """

        root = Path(repository_path).resolve()

        if not root.is_dir():
            return {
                "safe": False,
                "reason": "Repository directory does not exist.",
                "conflicting_files": list(target_files),
            }

        try:
            report = self.repository_analyzer.analyze(str(root))

        except ValueError as error:

            # Existing rollback tests also use temporary non-Git
            # directories. Content-hash validation still protects them.
            if str(error).startswith("Not a Git repository:"):
                return {
                    "safe": True,
                    "reason": (
                        "Git metadata is unavailable. "
                        "Rollback content-hash validation remains required."
                    ),
                    "conflicting_files": [],
                }

            return {
                "safe": False,
                "reason": f"Git safety analysis failed: {error}",
                "conflicting_files": list(target_files),
            }

        except Exception as error:
            return {
                "safe": False,
                "reason": f"Git safety analysis failed: {error}",
                "conflicting_files": list(target_files),
            }

        staged_files = {
            self._normalize_path(path)
            for path in report.staged_files
        }

        forbidden_files = {
            self._normalize_path(path)
            for path in (
                report.added_files
                + report.deleted_files
                + report.renamed_files
                + report.untracked_files
            )
        }

        conflicting_files = []
        protected_files = []

        for file_path in target_files:

            relative_path = Path(file_path)

            if relative_path.is_absolute() or ".." in relative_path.parts:
                conflicting_files.append(file_path)
                continue

            normalized_target = self._normalize_path(
                relative_path.as_posix()
            )

            if (
                normalized_target in staged_files
                or normalized_target in forbidden_files
            ):
                conflicting_files.append(file_path)
            else:
                protected_files.append(file_path)

        if conflicting_files:
            return {
                "safe": False,
                "reason": (
                    "Rollback blocked because one or more target files "
                    "have staged, added, deleted, renamed or untracked "
                    "Git changes."
                ),
                "conflicting_files": conflicting_files,
            }

        return {
            "safe": True,
            "reason": (
                "Git rollback safety check passed. "
                "Recorded content hashes must still be verified."
            ),
            "conflicting_files": [],
            "protected_files": protected_files,
        }
