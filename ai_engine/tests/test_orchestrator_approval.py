
from types import SimpleNamespace

from orchestrator.engine import RepoPilotOrchestrator
from schemas.code_fix_report import CodeFixReport, PatchProposal
from schemas.test_report import TestReport


class FakeRepositoryAgent:
    def analyze_repository(self, repository_path):
        return SimpleNamespace(repository_path=repository_path)


class FakeBugAgent:
    def detect_bugs(self, repository_path):
        return SimpleNamespace(
            repository_path=repository_path,
            findings=[],
        )


class FakeFixAgent:
    def prepare_fixes(self, repository_path, changes):
        return CodeFixReport(
            repository_path=repository_path,
            total_changes=1,
            patches=[
                PatchProposal(
                    file_path="example.py",
                    finding_title="Example issue",
                    reason="Test proposed fix",
                    original_code="print('old')",
                    proposed_code="print('new')",
                    diff="-print('old')\n+print('new')",
                )
            ],
        )


class FakeTestingAgent:
    def plan_tests(self, repository_path, fix_report):
        return TestReport(
            repository_path=repository_path,
            total_patch_files=1,
            discovered_test_files=[],
            selected_test_files=[],
            suggested_commands=["pytest"],
            execution_status="not_executed",
            message="Tests have not been executed.",
        )


class FakeReviewAgent:
    def review(self, bug_report=None, fix_report=None, test_report=None):
        return SimpleNamespace(status="ready_for_human_review")


def create_orchestrator():
    return RepoPilotOrchestrator(
        repository_agent=FakeRepositoryAgent(),
        bug_agent=FakeBugAgent(),
        fix_agent=FakeFixAgent(),
        testing_agent=FakeTestingAgent(),
        review_agent=FakeReviewAgent(),
    )


def test_orchestrator_returns_approval_report(tmp_path):
    orchestrator = create_orchestrator()

    result = orchestrator.run(str(tmp_path))

    assert "approval_report" in result
    assert result["approval_report"].status == "pending"


def test_orchestrator_reports_all_patches_as_pending(tmp_path):
    orchestrator = create_orchestrator()

    result = orchestrator.run(str(tmp_path))

    approval_report = result["approval_report"]

    assert approval_report.total_patches == 1
    assert approval_report.pending_count == 1
    assert approval_report.approved_count == 0
    assert approval_report.rejected_count == 0


def test_orchestrator_keeps_human_approval_required(tmp_path):
    orchestrator = create_orchestrator()

    result = orchestrator.run(str(tmp_path))

    assert result["human_approval_required"] is True


def test_orchestrator_does_not_apply_changes(tmp_path):
    orchestrator = create_orchestrator()

    result = orchestrator.run(str(tmp_path))

    assert result["changes_applied"] is False
    assert result["approval_report"].changes_applied is False
