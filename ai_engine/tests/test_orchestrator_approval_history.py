
from types import SimpleNamespace

from approval.approval_manager import ApprovalManager
from approval.approval_storage import ApprovalStorage
from orchestrator.engine import RepoPilotOrchestrator


def test_orchestrator_retrieves_approval_history(tmp_path):

    database_path = tmp_path / "approvals.db"

    repository_path = str(tmp_path / "repository")

    manager = ApprovalManager(
        storage=ApprovalStorage(database_path)
    )

    patch = SimpleNamespace(
        file_path="main.py",
        finding_title="Potential issue",
        reason="Improve output.",
        original_code='print("Hello")',
        proposed_code='print("Hello World")',
        diff="sample diff",
    )

    fix_report = SimpleNamespace(
        repository_path=repository_path,
        patches=[patch],
    )

    manager.submit_decision(
        fix_report=fix_report,
        patch_index=0,
        decision="approved",
        reviewer="Abhinav",
        comment="Approved.",
    )

    orchestrator = RepoPilotOrchestrator(
        approval_manager=manager
    )

    history = orchestrator.get_approval_history(
        repository_path
    )

    assert len(history) == 1
    assert history[0]["decision"] == "approved"
    assert history[0]["reviewer"] == "Abhinav"


def test_orchestrator_returns_empty_history_for_new_repository(tmp_path):

    manager = ApprovalManager(
        storage=ApprovalStorage(
            tmp_path / "approvals.db"
        )
    )

    orchestrator = RepoPilotOrchestrator(
        approval_manager=manager
    )

    history = orchestrator.get_approval_history(
        str(tmp_path / "new_repository")
    )

    assert history == []
