
from datetime import datetime, timezone

from types import SimpleNamespace

from approval.approval_manager import ApprovalManager
from approval.approval_storage import ApprovalStorage
from schemas.approval_report import PatchDecision


def create_report(repository_path):

    patch = SimpleNamespace(
        file_path="main.py",
        finding_title="Potential issue",
        reason="Improve output.",
        original_code='print("Hello")',
        proposed_code='print("Hello World")',
        diff="sample diff",
    )

    return SimpleNamespace(
        repository_path=repository_path,
        patches=[patch],
    )


def test_same_run_id_cannot_share_decisions_between_repositories(tmp_path):

    storage = ApprovalStorage(tmp_path / "approvals.db")

    manager = ApprovalManager(storage=storage)

    report_one = create_report(
        str(tmp_path / "repository_one")
    )

    report_two = create_report(
        str(tmp_path / "repository_two")
    )

    manager.submit_decision(
        fix_report=report_one,
        patch_index=0,
        decision="approved",
        reviewer="Abhinav",
        run_id="shared-run-001",
    )

    restored_report = manager.get_report(
        fix_report=report_two,
        run_id="shared-run-001",
    )

    assert restored_report.approved_count == 0
    assert restored_report.rejected_count == 0
    assert restored_report.pending_count == 1


def test_repository_history_remains_isolated(tmp_path):

    storage = ApprovalStorage(tmp_path / "approvals.db")

    decision = PatchDecision(
        run_id="run-001",
        patch_id="patch-001",
        patch_index=0,
        decision="approved",
        reviewer="Abhinav",
        comment="Approved.",
        created_at=datetime.now(timezone.utc),
    )

    repository_one = str(tmp_path / "repository_one")
    repository_two = str(tmp_path / "repository_two")

    storage.save_decision(repository_one, decision)

    history_one = storage.get_history(repository_one)
    history_two = storage.get_history(repository_two)

    assert len(history_one) == 1
    assert len(history_two) == 0
