
from git import Repo
from types import SimpleNamespace

from orchestrator.engine import RepoPilotOrchestrator
from approval.approval_manager import ApprovalManager
from patching.patch_applier import PatchApplier


def initialize_git_repository(path):
    repo = Repo.init(path)

    repo.config_writer().set_value(
        "user", "name", "RepoPilot Test"
    ).release()

    repo.config_writer().set_value(
        "user", "email", "test@example.com"
    ).release()

    return repo


def commit_initial_files(repo, filenames):
    repo.index.add(filenames)
    repo.index.commit("Initial test commit")


def create_run_result(tmp_path, patches):
    fix_report = SimpleNamespace(
        repository_path=str(tmp_path),
        patches=patches,
    )

    approval_manager = ApprovalManager()
    approval_report = approval_manager.get_report(fix_report)

    return {
        "fix_report": fix_report,
        "approval_report": approval_report,
        "application_report": None,
        "changes_applied": False,
    }


def create_patch(file_path, original_code, proposed_code):
    return SimpleNamespace(
        file_path=file_path,
        original_code=original_code,
        proposed_code=proposed_code,
    )


def create_orchestrator():
    return RepoPilotOrchestrator(
        approval_manager=ApprovalManager(),
        patch_applier=PatchApplier(),
    )


def test_orchestrator_records_human_approval(tmp_path):
    orchestrator = create_orchestrator()

    run_result = create_run_result(
        tmp_path,
        [create_patch("example.py", "old", "new")],
    )

    report = orchestrator.record_patch_decision(
        run_result,
        patch_index=0,
        decision="approved",
    )

    assert report.approved_count == 1
    assert report.pending_count == 0
    assert run_result["approval_report"] is report


def test_orchestrator_does_not_apply_pending_patches(tmp_path):
    source = tmp_path / "example.py"
    source.write_text("old", encoding="utf-8")

    orchestrator = create_orchestrator()

    run_result = create_run_result(
        tmp_path,
        [create_patch("example.py", "old", "new")],
    )

    report = orchestrator.apply_approved_changes(run_result)

    assert source.read_text(encoding="utf-8") == "old"
    assert report.changes_applied is False
    assert run_result["changes_applied"] is False


def test_orchestrator_applies_approved_patches(tmp_path):
    repo = initialize_git_repository(tmp_path)

    source = tmp_path / "example.py"
    source.write_text("old", encoding="utf-8")

    commit_initial_files(repo, ["example.py"])

    orchestrator = create_orchestrator()

    run_result = create_run_result(
        tmp_path,
        [create_patch("example.py", "old", "new")],
    )

    orchestrator.record_patch_decision(
        run_result,
        patch_index=0,
        decision="approved",
    )

    report = orchestrator.apply_approved_changes(run_result)

    assert source.read_text(encoding="utf-8") == "new"
    assert report.changes_applied is True
    assert run_result["changes_applied"] is True


def test_orchestrator_never_applies_rejected_patches(tmp_path):
    source = tmp_path / "example.py"
    source.write_text("old", encoding="utf-8")

    orchestrator = create_orchestrator()

    run_result = create_run_result(
        tmp_path,
        [create_patch("example.py", "old", "new")],
    )

    orchestrator.record_patch_decision(
        run_result,
        patch_index=0,
        decision="rejected",
    )

    report = orchestrator.apply_approved_changes(run_result)

    assert source.read_text(encoding="utf-8") == "old"
    assert report.changes_applied is False


def test_orchestrator_applies_only_approved_patches(tmp_path):
    repo = initialize_git_repository(tmp_path)

    first_file = tmp_path / "first.py"
    second_file = tmp_path / "second.py"

    first_file.write_text("first_old", encoding="utf-8")
    second_file.write_text("second_old", encoding="utf-8")

    commit_initial_files(repo, ["first.py", "second.py"])

    orchestrator = create_orchestrator()

    run_result = create_run_result(
        tmp_path,
        [
            create_patch("first.py", "first_old", "first_new"),
            create_patch("second.py", "second_old", "second_new"),
        ],
    )

    orchestrator.record_patch_decision(
        run_result,
        patch_index=0,
        decision="approved",
    )

    orchestrator.record_patch_decision(
        run_result,
        patch_index=1,
        decision="rejected",
    )

    report = orchestrator.apply_approved_changes(run_result)

    assert first_file.read_text(encoding="utf-8") == "first_new"
    assert second_file.read_text(encoding="utf-8") == "second_old"

    assert report.applied_patches == 1
    assert report.skipped_patches == 1
    assert report.changes_applied is True


def test_orchestrator_requires_approval_report(tmp_path):
    orchestrator = create_orchestrator()

    run_result = {
        "fix_report": SimpleNamespace(
            repository_path=str(tmp_path),
            patches=[],
        ),
        "approval_report": None,
    }

    try:
        orchestrator.apply_approved_changes(run_result)
        assert False, "Expected ValueError"
    except ValueError:
        assert True
