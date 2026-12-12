
import hashlib
import json
import os
import re
import tempfile
import uuid

from datetime import datetime, timezone
from pathlib import Path, PurePosixPath

from schemas.rollback_report import RollbackReport
from git_integration.safety_guard import GitSafetyGuard


class RollbackManager:
    """
    Manages safe rollback of previously applied patches.

    Rollback is allowed only when:
    1. The rollback record is valid.
    2. The repository matches the recorded repository.
    3. Target files match their recorded post-patch hashes.
    4. Git safety checks allow rollback.
    """

    def __init__(self, backup_directory=None, safety_guard=None):

        if backup_directory is None:
            backup_directory = (
                Path(__file__).resolve().parent.parent
                / "data"
                / "rollback"
            )

        self.backup_directory = Path(backup_directory).resolve()
        self.backup_directory.mkdir(parents=True, exist_ok=True)

        self.safety_guard = safety_guard or GitSafetyGuard()

    @staticmethod
    def calculate_hash(content: str) -> str:
        return hashlib.sha256(content.encode("utf-8")).hexdigest()

    @staticmethod
    def _valid_rollback_id(rollback_id: str) -> bool:
        if not isinstance(rollback_id, str):
            return False

        try:
            return str(uuid.UUID(rollback_id)) == rollback_id.lower()
        except (ValueError, AttributeError):
            return False

    @staticmethod
    def _safe_relative_path(file_path: str):

        if not isinstance(file_path, str) or not file_path:
            raise ValueError("Invalid file path.")

        if "\x00" in file_path or "\\" in file_path:
            raise ValueError("Invalid file path format.")

        relative_path = PurePosixPath(file_path)

        if relative_path.is_absolute():
            raise ValueError("Absolute paths are not allowed.")

        if any(part in ("", ".", "..") for part in relative_path.parts):
            raise ValueError("Unsafe relative path.")

        if relative_path.as_posix() != file_path:
            raise ValueError("Non-canonical file path.")

        return Path(*relative_path.parts)

    @staticmethod
    def _reject_symlink_components(root: Path, target: Path):

        current = root

        try:
            relative = target.relative_to(root)
        except ValueError:
            raise ValueError("Path escapes repository.")

        for part in relative.parts:
            current = current / part

            if current.is_symlink():
                raise ValueError(
                    f"Symbolic links are not supported: {current}"
                )

    @staticmethod
    def _write_json_atomic(path: Path, data: dict):

        temporary_path = path.with_name(
            f"{path.stem}.{uuid.uuid4().hex}.tmp"
        )

        try:
            with temporary_path.open("w", encoding="utf-8") as file:
                json.dump(data, file, indent=4)
                file.flush()
                os.fsync(file.fileno())

            os.replace(temporary_path, path)

        finally:
            if temporary_path.exists():
                temporary_path.unlink()

    @staticmethod
    def _stage_file(target: Path, content: str) -> Path:

        temporary_path = None

        try:
            with tempfile.NamedTemporaryFile(
                mode="w",
                encoding="utf-8",
                newline="",
                dir=target.parent,
                delete=False,
            ) as temporary:

                temporary.write(content)
                temporary.flush()
                os.fsync(temporary.fileno())

                temporary_path = Path(temporary.name)

            return temporary_path

        except Exception:
            if temporary_path and temporary_path.exists():
                temporary_path.unlink()
            raise

    def create_rollback_record(
        self,
        repository_path: str,
        original_files: dict,
        updated_files: dict,
    ) -> str:

        root = Path(repository_path).resolve()

        if not root.is_dir():
            raise ValueError("Valid repository directory required.")

        if not isinstance(original_files, dict):
            raise ValueError("Original files must be a dictionary.")

        if not isinstance(updated_files, dict):
            raise ValueError("Updated files must be a dictionary.")

        if not original_files:
            raise ValueError("At least one file is required.")

        normalized_original = {}
        normalized_updated = {}

        for target, content in original_files.items():

            resolved = Path(target).resolve()

            if resolved in normalized_original:
                raise ValueError("Duplicate file path.")

            normalized_original[resolved] = content

        for target, content in updated_files.items():

            resolved = Path(target).resolve()

            if resolved in normalized_updated:
                raise ValueError("Duplicate file path.")

            normalized_updated[resolved] = content

        if set(normalized_original) != set(normalized_updated):
            raise ValueError(
                "Original and updated file sets do not match."
            )

        files = []

        for target, original_content in normalized_original.items():

            if not isinstance(original_content, str):
                raise ValueError("Original file content must be text.")

            updated_content = normalized_updated[target]

            if not isinstance(updated_content, str):
                raise ValueError("Updated file content must be text.")

            try:
                relative_path = target.relative_to(root)
            except ValueError:
                raise ValueError(
                    "Rollback file is outside the repository."
                )

            self._reject_symlink_components(root, target)

            if not target.is_file():
                raise ValueError(f"File does not exist: {target}")

            actual_content = target.read_text(encoding="utf-8")

            if actual_content != updated_content:
                raise ValueError(
                    f"File content does not match expected updated "
                    f"content: {relative_path}"
                )

            files.append({
                "file_path": relative_path.as_posix(),
                "original_content": original_content,
                "updated_hash": self.calculate_hash(updated_content),
            })

        rollback_id = str(uuid.uuid4())

        record = {
            "rollback_id": rollback_id,
            "repository_path": str(root),
            "status": "active",
            "files": files,
        }

        record_path = self.backup_directory / f"{rollback_id}.json"

        self._write_json_atomic(record_path, record)

        return rollback_id

    def _failure(
        self,
        root: Path,
        rollback_id: str,
        status: str,
        message: str,
    ) -> RollbackReport:

        return RollbackReport(
            repository_path=str(root),
            rollback_id=rollback_id,
            status=status,
            errors=[message],
            rollback_completed=False,
        )

    def _validate_record(
        self,
        root: Path,
        rollback_id: str,
        record: dict,
    ):

        if not isinstance(record, dict):
            raise ValueError("Invalid rollback record format.")

        status = record.get("status")

        if status == "consumed":
            raise PermissionError(
                "This rollback record has already been consumed."
            )

        if status != "active":
            raise ValueError("Invalid rollback record status.")

        allowed_keys = {
            "rollback_id",
            "repository_path",
            "status",
            "files",
        }

        if set(record.keys()) != allowed_keys:
            raise ValueError(
                "Unexpected or missing rollback record fields."
            )

        if record["rollback_id"] != rollback_id:
            raise PermissionError("Rollback record ID mismatch.")

        if record["repository_path"] != str(root):
            raise PermissionError(
                "Rollback record belongs to another repository."
            )

        files = record["files"]

        if not isinstance(files, list) or not files:
            raise ValueError("Rollback record contains no valid files.")

        validated_files = []
        seen_paths = set()

        for item in files:

            if not isinstance(item, dict):
                raise ValueError("Invalid file entry in rollback record.")

            if set(item.keys()) != {
                "file_path",
                "original_content",
                "updated_hash",
            }:
                raise ValueError(
                    "Unexpected or missing file entry fields."
                )

            relative_path = self._safe_relative_path(item["file_path"])

            if relative_path.as_posix() in seen_paths:
                raise ValueError("Duplicate file path in rollback record.")

            seen_paths.add(relative_path.as_posix())

            original_content = item["original_content"]
            updated_hash = item["updated_hash"]

            if not isinstance(original_content, str):
                raise ValueError("Invalid original file content.")

            if (
                not isinstance(updated_hash, str)
                or re.fullmatch(r"[0-9a-f]{64}", updated_hash) is None
            ):
                raise ValueError("Invalid updated file hash.")

            unresolved_target = root / relative_path

            self._reject_symlink_components(root, unresolved_target)

            target = unresolved_target.resolve()

            try:
                target.relative_to(root)
            except ValueError:
                raise PermissionError("Rollback path escapes repository.")

            if not target.is_file():
                raise PermissionError(f"Missing file: {relative_path}")

            current_content = target.read_text(encoding="utf-8")

            if self.calculate_hash(current_content) != updated_hash:
                raise PermissionError(
                    f"File changed since patch application: {relative_path}"
                )

            validated_files.append({
                "target": target,
                "original_content": original_content,
                "current_content": current_content,
                "updated_hash": updated_hash,
            })

        return validated_files

    def rollback(
        self,
        repository_path: str,
        rollback_id: str,
    ) -> RollbackReport:

        root = Path(repository_path).resolve()

        if not root.is_dir():
            raise ValueError("Valid repository directory required.")

        # Reject unsafe IDs before constructing a record path.
        if (
            not isinstance(rollback_id, str)
            or not rollback_id
            or "/" in rollback_id
            or "\\" in rollback_id
            or "\x00" in rollback_id
            or rollback_id in (".", "..")
        ):
            return self._failure(
                root,
                str(rollback_id),
                "blocked",
                "Invalid rollback ID.",
            )

        record_path = self.backup_directory / f"{rollback_id}.json"

        if not record_path.is_file():
            return self._failure(
                root,
                rollback_id,
                "not_found",
                "Rollback record not found.",
            )

        if not self._valid_rollback_id(rollback_id):
            return self._failure(
                root,
                rollback_id,
                "blocked",
                "Invalid rollback ID format.",
            )

        try:
            record = json.loads(
                record_path.read_text(encoding="utf-8")
            )

            validated_files = self._validate_record(
                root,
                rollback_id,
                record,
            )

        except PermissionError as error:
            return self._failure(
                root,
                rollback_id,
                "blocked",
                str(error),
            )

        except (
            OSError,
            UnicodeError,
            json.JSONDecodeError,
            ValueError,
        ) as error:
            return self._failure(
                root,
                rollback_id,
                "failed",
                str(error),
            )

        # Run Git safety checks after validating the rollback record.
        target_files = [
            item["target"].relative_to(root).as_posix()
            for item in validated_files
        ]

        try:
            safety_result = (
                self.safety_guard.check_rollback_repository(
                    str(root),
                    target_files,
                )
            )

        except Exception as error:
            return self._failure(
                root,
                rollback_id,
                "blocked",
                f"Git rollback safety check failed: {error}",
            )

        if not safety_result.get("safe", False):
            return self._failure(
                root,
                rollback_id,
                "blocked",
                safety_result.get(
                    "reason",
                    "Git safety check blocked rollback.",
                ),
            )

        # Recheck hashes immediately before staging restoration files.
        try:
            for item in validated_files:

                current_content = item["target"].read_text(
                    encoding="utf-8"
                )

                if self.calculate_hash(current_content) != item["updated_hash"]:
                    raise PermissionError(
                        "File changed during rollback validation: "
                        f"{item['target']}"
                    )

        except (OSError, UnicodeError, PermissionError) as error:
            return self._failure(
                root,
                rollback_id,
                "blocked",
                str(error),
            )

        staged_files = {}
        replaced_targets = []
        restored_files = []

        try:
            # Stage all original contents before replacing any target.
            for item in validated_files:

                target = item["target"]

                staged_files[target] = self._stage_file(
                    target,
                    item["original_content"],
                )

            # Replace files atomically.
            for target, temporary_path in staged_files.items():

                os.replace(temporary_path, target)

                replaced_targets.append(target)

                restored_files.append(
                    target.relative_to(root).as_posix()
                )

        except Exception as error:

            recovery_errors = []

            # Recover pre-rollback contents if replacement fails.
            for target in reversed(replaced_targets):

                try:
                    current_content = next(
                        item["current_content"]
                        for item in validated_files
                        if item["target"] == target
                    )

                    recovery_file = self._stage_file(
                        target,
                        current_content,
                    )

                    os.replace(recovery_file, target)

                except Exception as recovery_error:
                    recovery_errors.append(
                        f"{target}: {recovery_error}"
                    )

            for temporary_path in staged_files.values():

                if temporary_path.exists():
                    try:
                        temporary_path.unlink()
                    except OSError:
                        pass

            errors = [
                f"Rollback replacement failed: {error}"
            ]

            if recovery_errors:
                errors.append(
                    "Recovery was incomplete: "
                    + "; ".join(recovery_errors)
                )

            return RollbackReport(
                repository_path=str(root),
                rollback_id=rollback_id,
                status="failed",
                restored_files=[],
                errors=errors,
                rollback_completed=False,
            )

        # Consume the record only after all files are restored.
        record["status"] = "consumed"
        record["consumed_at"] = datetime.now(
            timezone.utc
        ).isoformat()

        try:
            self._write_json_atomic(record_path, record)

        except OSError as error:
            return RollbackReport(
                repository_path=str(root),
                rollback_id=rollback_id,
                status="failed",
                restored_files=restored_files,
                errors=[
                    "Files were restored, but the rollback record "
                    f"could not be marked consumed: {error}"
                ],
                rollback_completed=False,
            )

        return RollbackReport(
            repository_path=str(root),
            rollback_id=rollback_id,
            status="rolled_back",
            restored_files=restored_files,
            rollback_completed=True,
        )
