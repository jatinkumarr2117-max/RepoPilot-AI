
from types import SimpleNamespace

from approval.approval_manager import ApprovalManager
from approval.approval_storage import ApprovalStorage


def create_fix_report():

    patch = SimpleNamespace(
        file_path="main.py",
        finding_title="Potential issue",
        reason="Improve the output.",
        original_code='print("Hello")',
        proposed_code='print("Hello World")',
        diff="sample diff",
    )

    return SimpleNamespace(
        repository_path="C:/test/repository",
        patches=[patch],
    )


def test_approval_survives_manager_restart(tmp_path):

    database_path = tmp_path / "approvals.db"

    fix_report = create_fix_report()

    # First manager records an approval.
    storage_one = ApprovalStorage(database_path)

    manager_one = ApprovalManager(storage=storage_one)

    report_one = manager_one.submit_decision(
        fix_report=fix_report,
        patch_index=0,
        decision="approved",
        reviewer="Abhinav",
        comment="Approved for testing.",
    )

    run_id = report_one.run_id

    assert report_one.approved_count == 1

    # Create a completely new manager using the same database.
    storage_two = ApprovalStorage(database_path)

    manager_two = ApprovalManager(storage=storage_two)

    # Retrieve using the original execution run ID.
    restored_report = manager_two.get_report(
        fix_report=fix_report,
        run_id=run_id,
    )

    assert restored_report.approved_count == 1
    assert restored_report.pending_count == 0
    assert restored_report.decisions[0].reviewer == "Abhinav"


def test_different_runs_do_not_share_approvals(tmp_path):

    database_path = tmp_path / "approvals.db"

    fix_report = create_fix_report()

    manager = ApprovalManager(
        storage=ApprovalStorage(database_path)
    )

    first_report = manager.submit_decision(
        fix_report=fix_report,
        patch_index=0,
        decision="approved",
    )

    second_run_id = "independent-run-002"

    second_report = manager.get_report(
        fix_report=fix_report,
        run_id=second_run_id,
    )

    assert first_report.run_id != second_report.run_id
    assert first_report.approved_count == 1
    assert second_report.approved_count == 0
    assert second_report.pending_count == 1
