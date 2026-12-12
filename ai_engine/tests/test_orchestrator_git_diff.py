
from types import SimpleNamespace

from git import Repo

from orchestrator.engine import RepoPilotOrchestrator
from approval.approval_manager import ApprovalManager
from patching.patch_applier import PatchApplier


class FakeRepositoryAgent:

    def analyze_repository(self, repository_path):
        return SimpleNamespace(repository_path=repository_path)


class FakeBugAgent:

    def detect_bugs(self, repository_path):
        return SimpleNamespace(findings=[])


class FakeFixAgent:

    def prepare_fixes(self, repository_path, changes):
        return SimpleNamespace(
            repository_path=repository_path,
            patches=[],
        )


class FakeTestingAgent:

    def plan_tests(self, repository_path, fix_report):
        return SimpleNamespace(
            model_dump=lambda: {
                "status": "planned",
                "success": False,
            }
        )


class FakeReviewAgent:

    def review(self, bug_report=None, fix_report=None, test_report=None):
        return SimpleNamespace(status="completed")


def initialize_repository(path):
    repo = Repo.init(path)

    repo.config_writer().set_value(
        "user", "name", "RepoPilot Test"
    ).release()

    repo.config_writer().set_value(
        "user", "email", "test@example.com"
    ).release()

    file_path = path / "example.py"
    file_path.write_text("original content", encoding="utf-8")

    repo.index.add(["example.py"])
    repo.index.commit("Initial commit")

    return repo


def create_orchestrator():
    return RepoPilotOrchestrator(
        repository_agent=FakeRepositoryAgent(),
        bug_agent=FakeBugAgent(),
        fix_agent=FakeFixAgent(),
        testing_agent=FakeTestingAgent(),
        review_agent=FakeReviewAgent(),
        approval_manager=ApprovalManager(),
        patch_applier=PatchApplier(),
    )


def test_orchestrator_returns_git_diff_report(tmp_path):
    initialize_repository(tmp_path)

    file_path = tmp_path / "example.py"
    file_path.write_text("modified content", encoding="utf-8")

    orchestrator = create_orchestrator()

    result = orchestrator.run(str(tmp_path))

    report = result["git_diff_report"]

    assert report is not None
    assert report.has_changes is True
    assert "example.py" in report.unstaged_files


def test_orchestrator_returns_untracked_files(tmp_path):
    initialize_repository(tmp_path)

    new_file = tmp_path / "new_file.py"
    new_file.write_text("new content", encoding="utf-8")

    orchestrator = create_orchestrator()

    result = orchestrator.run(str(tmp_path))

    report = result["git_diff_report"]

    assert report is not None
    assert "new_file.py" in report.untracked_files


def test_orchestrator_returns_empty_git_diff_for_clean_repository(tmp_path):
    initialize_repository(tmp_path)

    orchestrator = create_orchestrator()

    result = orchestrator.run(str(tmp_path))

    report = result["git_diff_report"]

    assert report is not None
    assert report.has_changes is False
    assert report.total_changed_files == 0


def test_orchestrator_refreshes_git_diff_after_approved_patch(tmp_path):
    initialize_repository(tmp_path)

    orchestrator = create_orchestrator()

    # Create a patch proposal.
    patch = SimpleNamespace(
        file_path="example.py",
        original_code="original content",
        proposed_code="updated content",
    )

    fix_report = SimpleNamespace(
        repository_path=str(tmp_path),
        patches=[patch],
    )

    # Generate the initial approval report.
    approval_report = orchestrator.approval_manager.get_report(
        fix_report
    )

    # Generate the initial Git Diff report.
    initial_git_diff = orchestrator.git_diff_analyzer.analyze(
        str(tmp_path)
    )

    run_result = {
        "fix_report": fix_report,
        "approval_report": approval_report,
        "application_report": None,
        "changes_applied": False,
        "git_diff_report": initial_git_diff,
    }

    # Approve the proposed patch.
    orchestrator.record_patch_decision(
        run_result=run_result,
        patch_index=0,
        decision="approved",
        reviewer="test_user",
        comment="Approved for testing",
    )

    # Apply the approved patch.
    application_report = orchestrator.apply_approved_changes(
        run_result
    )

    # Verify that the patch was applied.
    assert application_report.changes_applied is True

    assert (
        tmp_path / "example.py"
    ).read_text(encoding="utf-8") == "updated content"

    # Verify that the Git Diff report was refreshed.
    refreshed_report = run_result["git_diff_report"]

    assert refreshed_report is not None
    assert refreshed_report.has_changes is True
    assert "example.py" in refreshed_report.unstaged_files
    assert refreshed_report.unstaged_diff_text != ""
