
import os
import tempfile

from pathlib import Path

from schemas.patch_application_report import PatchApplicationReport
from git_integration.safety_guard import GitSafetyGuard
from patching.rollback_manager import RollbackManager


class PatchApplier:

    def __init__(
        self,
        safety_guard=None,
        rollback_manager=None,
    ):
        self.safety_guard = safety_guard or GitSafetyGuard()

        self.rollback_manager = (
            rollback_manager or RollbackManager()
        )

    def apply_approved_patches(
        self,
        repository_path: str,
        fix_report,
        approval_report,
    ) -> PatchApplicationReport:

        root = Path(repository_path).resolve()

        if not root.exists() or not root.is_dir():
            raise ValueError("A valid repository directory is required.")

        if Path(fix_report.repository_path).resolve() != root:
            raise ValueError("Fix report belongs to a different repository.")

        if Path(approval_report.repository_path).resolve() != root:
            raise ValueError("Approval report belongs to a different repository.")

        patches = fix_report.patches
        total = len(patches)

        decisions = {
            item.patch_index: item.decision
            for item in approval_report.decisions
        }

        for index in decisions:
            if index < 0 or index >= total:
                raise ValueError("Invalid patch index in approval report.")

        approved_indexes = [
            index for index in range(total)
            if decisions.get(index) == "approved"
        ]

        skipped = total - len(approved_indexes)

        if not approved_indexes:
            return PatchApplicationReport(
                repository_path=str(root),
                status="no_changes",
                total_patches=total,
                approved_patches=0,
                applied_patches=0,
                skipped_patches=skipped,
                changes_applied=False,
            )

        approved_patches = [
            patches[index] for index in approved_indexes
        ]

        target_files = [
            patch.file_path for patch in approved_patches
        ]

        safety_report = self.safety_guard.check_repository(
            str(root),
            target_files,
        )

        if not safety_report.can_apply_patches:
            return PatchApplicationReport(
                repository_path=str(root),
                status="blocked",
                total_patches=total,
                approved_patches=len(approved_indexes),
                applied_patches=0,
                skipped_patches=skipped,
                safety_check_passed=False,
                blocked_files=safety_report.conflicting_files,
                errors=[safety_report.reason],
                changes_applied=False,
            )

        updated_files = {}
        original_files = {}
        applied_file_names = []

        try:
            for index in approved_indexes:

                patch = patches[index]
                relative_path = Path(patch.file_path)

                if relative_path.is_absolute():
                    raise ValueError(
                        f"Absolute paths are not allowed: {patch.file_path}"
                    )

                target = (root / relative_path).resolve()

                try:
                    target.relative_to(root)
                except ValueError:
                    raise ValueError(
                        f"Path escapes repository: {patch.file_path}"
                    )

                if target.is_symlink():
                    raise ValueError(
                        f"Symbolic links are not supported: {patch.file_path}"
                    )

                if not target.is_file():
                    raise ValueError(
                        f"Target file does not exist: {patch.file_path}"
                    )

                if target not in updated_files:
                    original_content = target.read_text(
                        encoding="utf-8"
                    )

                    original_files[target] = original_content
                    updated_files[target] = original_content

                if not patch.original_code:
                    raise ValueError(
                        f"Original code is empty for patch {index}."
                    )

                current_content = updated_files[target]

                occurrences = current_content.count(
                    patch.original_code
                )

                if occurrences != 1:
                    raise ValueError(
                        f"Patch {index} expected exactly one match "
                        f"in {patch.file_path}, found {occurrences}."
                    )

                updated_files[target] = current_content.replace(
                    patch.original_code,
                    patch.proposed_code,
                    1,
                )

                if patch.file_path not in applied_file_names:
                    applied_file_names.append(patch.file_path)

        except Exception as error:
            return PatchApplicationReport(
                repository_path=str(root),
                status="failed",
                total_patches=total,
                approved_patches=len(approved_indexes),
                applied_patches=0,
                skipped_patches=skipped,
                safety_check_passed=True,
                errors=[str(error)],
                changes_applied=False,
            )

        temporary_files = {}
        replaced_files = []
        rollback_id = None

        try:
            # Stage every updated file first.
            for target, new_content in updated_files.items():

                with tempfile.NamedTemporaryFile(
                    mode="w",
                    encoding="utf-8",
                    newline="",
                    dir=target.parent,
                    delete=False,
                ) as temporary:

                    temporary.write(new_content)
                    temporary_files[target] = Path(temporary.name)

            # Replace originals.
            for target, temporary_path in temporary_files.items():

                os.replace(temporary_path, target)
                replaced_files.append(target)

            # Create the persistent recovery record.
            rollback_id = self.rollback_manager.create_rollback_record(
                repository_path=str(root),
                original_files=original_files,
                updated_files=updated_files,
            )

        except Exception as error:

            restoration_errors = []

            # Restore files if application or backup creation failed.
            for target in reversed(replaced_files):

                try:
                    target.write_text(
                        original_files[target],
                        encoding="utf-8",
                    )

                except Exception as restoration_error:
                    restoration_errors.append(
                        f"{target}: {restoration_error}"
                    )

            for temporary_path in temporary_files.values():

                if temporary_path.exists():
                    try:
                        temporary_path.unlink()
                    except OSError:
                        pass

            errors = [str(error)]

            if restoration_errors:
                errors.append(
                    "Automatic restoration was incomplete: "
                    + "; ".join(restoration_errors)
                )

            return PatchApplicationReport(
                repository_path=str(root),
                status="failed",
                total_patches=total,
                approved_patches=len(approved_indexes),
                applied_patches=0,
                skipped_patches=skipped,
                safety_check_passed=True,
                errors=errors,
                changes_applied=bool(
                    replaced_files and restoration_errors
                ),
            )

        return PatchApplicationReport(
            repository_path=str(root),
            status="applied",
            total_patches=total,
            approved_patches=len(approved_indexes),
            applied_patches=len(approved_indexes),
            skipped_patches=skipped,
            applied_files=applied_file_names,
            safety_check_passed=True,
            changes_applied=True,
            rollback_id=rollback_id,
        )
