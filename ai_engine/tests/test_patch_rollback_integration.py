
from pathlib import Path
from types import SimpleNamespace

from patching.patch_applier import PatchApplier
from patching.rollback_manager import RollbackManager
from schemas.approval_report import PatchDecision


class FakeSafetyGuard:

    def check_repository(self, repository_path, target_files):
        return SimpleNamespace(
            can_apply_patches=True,
            conflicting_files=[],
            reason="",
        )


def test_successful_patch_creates_rollback_record(tmp_path):

    repository = tmp_path / "repository"
    repository.mkdir()

    backup_directory = tmp_path / "backups"

    source = repository / "example.py"

    original = "print('old')"
    updated = "print('new')"

    source.write_text(original, encoding="utf-8")

    fix_report = SimpleNamespace(
        repository_path=str(repository),
        patches=[
            SimpleNamespace(
                file_path="example.py",
                original_code=original,
                proposed_code=updated,
                finding_title="Test finding",
                reason="Test fix",
            )
        ],
    )

    approval_report = SimpleNamespace(
        repository_path=str(repository),
        decisions=[
            PatchDecision(
                patch_index=0,
                decision="approved",
                run_id="test-run",
            )
        ],
    )

    rollback_manager = RollbackManager(backup_directory)

    applier = PatchApplier(
        safety_guard=FakeSafetyGuard(),
        rollback_manager=rollback_manager,
    )

    report = applier.apply_approved_patches(
        str(repository),
        fix_report,
        approval_report,
    )

    assert report.status == "applied"
    assert report.changes_applied is True
    assert report.rollback_id is not None

    assert source.read_text(encoding="utf-8") == updated

    record_path = (
        backup_directory / f"{report.rollback_id}.json"
    )

    assert record_path.is_file()


def test_created_rollback_record_can_restore_patch(tmp_path):

    repository = tmp_path / "repository"
    repository.mkdir()

    backup_directory = tmp_path / "backups"

    source = repository / "example.py"

    original = "print('old')"
    updated = "print('new')"

    source.write_text(original, encoding="utf-8")

    fix_report = SimpleNamespace(
        repository_path=str(repository),
        patches=[
            SimpleNamespace(
                file_path="example.py",
                original_code=original,
                proposed_code=updated,
                finding_title="Test finding",
                reason="Test fix",
            )
        ],
    )

    approval_report = SimpleNamespace(
        repository_path=str(repository),
        decisions=[
            PatchDecision(
                patch_index=0,
                decision="approved",
                run_id="test-run",
            )
        ],
    )

    rollback_manager = RollbackManager(backup_directory)

    applier = PatchApplier(
        safety_guard=FakeSafetyGuard(),
        rollback_manager=rollback_manager,
    )

    application_report = applier.apply_approved_patches(
        str(repository),
        fix_report,
        approval_report,
    )

    rollback_report = rollback_manager.rollback(
        str(repository),
        application_report.rollback_id,
    )

    assert rollback_report.status == "rolled_back"
    assert rollback_report.rollback_completed is True

    assert source.read_text(encoding="utf-8") == original

