from types import SimpleNamespace

from git import Repo

from orchestrator.engine import RepoPilotOrchestrator
from approval.approval_manager import ApprovalManager
from patching.patch_applier import PatchApplier


def initialize_repository(path):
    repo = Repo.init(path)

    repo.config_writer().set_value(
        "user", "name", "RepoPilot Test"
    ).release()

    repo.config_writer().set_value(
        "user", "email", "test@example.com"
    ).release()

    return repo


def test_orchestrator_rolls_back_applied_patch(tmp_path):

    repo = initialize_repository(tmp_path)

    source = tmp_path / "example.py"
    source.write_text("print('old')", encoding="utf-8")

    repo.index.add(["example.py"])
    repo.index.commit("Initial commit")

    original = "print('old')"
    updated = "print('new')"

    fix_report = SimpleNamespace(
        repository_path=str(tmp_path),
        patches=[
            SimpleNamespace(
                file_path="example.py",
                original_code=original,
                proposed_code=updated,
            )
        ],
    )

    approval_manager = ApprovalManager()

    approval_report = approval_manager.get_report(
        fix_report
    )

    run_result = {
        "fix_report": fix_report,
        "approval_report": approval_report,
        "application_report": None,
        "rollback_report": None,
        "changes_applied": False,
    }

    orchestrator = RepoPilotOrchestrator(
        approval_manager=approval_manager,
        patch_applier=PatchApplier(),
    )

    orchestrator.record_patch_decision(
        run_result,
        patch_index=0,
        decision="approved",
    )

    application_report = (
        orchestrator.apply_approved_changes(run_result)
    )

    assert application_report.status == "applied"
    assert source.read_text(encoding="utf-8") == updated

    rollback_report = (
        orchestrator.rollback_applied_changes(run_result)
    )

    assert rollback_report.status == "rolled_back"
    assert rollback_report.rollback_completed is True

    assert source.read_text(encoding="utf-8") == original

    assert run_result["rollback_report"] is rollback_report
    assert run_result["changes_applied"] is False


def test_orchestrator_rejects_rollback_without_application(tmp_path):

    orchestrator = RepoPilotOrchestrator()

    run_result = {
        "fix_report": SimpleNamespace(
            repository_path=str(tmp_path),
            patches=[],
        ),
        "approval_report": None,
        "application_report": None,
        "changes_applied": False,
    }

    try:
        orchestrator.rollback_applied_changes(run_result)
        assert False, "Expected ValueError"

    except ValueError:
        assert True


def test_orchestrator_cannot_rollback_twice(tmp_path):

    repo = initialize_repository(tmp_path)

    source = tmp_path / "example.py"
    source.write_text("old", encoding="utf-8")

    repo.index.add(["example.py"])
    repo.index.commit("Initial commit")

    fix_report = SimpleNamespace(
        repository_path=str(tmp_path),
        patches=[
            SimpleNamespace(
                file_path="example.py",
                original_code="old",
                proposed_code="new",
            )
        ],
    )

    approval_manager = ApprovalManager()

    run_result = {
        "fix_report": fix_report,
        "approval_report": approval_manager.get_report(
            fix_report
        ),
        "application_report": None,
        "rollback_report": None,
        "changes_applied": False,
    }

    orchestrator = RepoPilotOrchestrator(
        approval_manager=approval_manager,
        patch_applier=PatchApplier(),
    )

    orchestrator.record_patch_decision(
        run_result,
        patch_index=0,
        decision="approved",
    )

    orchestrator.apply_approved_changes(run_result)

    first_rollback = orchestrator.rollback_applied_changes(
        run_result
    )

    assert first_rollback.status == "rolled_back"

    second_rollback = orchestrator.rollback_applied_changes(
        run_result
    )

    assert second_rollback.status == "blocked"
    assert second_rollback.rollback_completed is False
    assert source.read_text(encoding="utf-8") == "old"