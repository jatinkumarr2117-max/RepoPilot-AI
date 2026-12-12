
from types import SimpleNamespace

from agents.bug_agent import BugDetectionAgent
from agents.fix_agent import CodeFixAgent

from orchestrator.engine import RepoPilotOrchestrator

from schemas.finding import Finding, AnalysisResult


class FakeAnalysisEngine:

    def __init__(self, finding):
        self.finding = finding

    def analyze_repository(self, repository_path):
        return AnalysisResult(
            repository_path=repository_path,
            total_files_discovered=1,
            total_files_analyzed=1,
            total_files_skipped=0,
            findings=[self.finding],
        )


class FakeRepositoryAgent:

    def analyze_repository(self, repository_path):
        return SimpleNamespace(
            repository_path=repository_path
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

    def review(
        self,
        bug_report=None,
        fix_report=None,
        test_report=None,
    ):
        return SimpleNamespace(status="completed")


def test_real_bug_and_fix_agents_work_together(tmp_path):

    source_file = tmp_path / "main.py"

    source_file.write_text(
        'print("Hello")\n',
        encoding="utf-8",
    )

    finding = Finding(
        title="Potential output issue",
        description="A test issue detected by analysis",
        language="Python",
        file_path="main.py",
        start_line=1,
        end_line=1,
        severity="Medium",
        evidence='print("Hello")',
        recommendation="Review the output statement.",
        confidence=0.95,
    )

    analysis_engine = FakeAnalysisEngine(finding)

    bug_agent = BugDetectionAgent(
        analysis_engine=analysis_engine
    )

    fix_agent = CodeFixAgent()

    orchestrator = RepoPilotOrchestrator(
        repository_agent=FakeRepositoryAgent(),
        bug_agent=bug_agent,
        fix_agent=fix_agent,
        testing_agent=FakeTestingAgent(),
        review_agent=FakeReviewAgent(),
    )

    result = orchestrator.run(str(tmp_path))

    # Verify that the real Bug Detection Agent found the issue.
    assert result["bug_report"].total_findings == 1

    # Verify that the real Code Fix Agent accepted the Finding.
    fix_report = result["fix_report"]

    assert fix_report.total_changes == 0
    assert fix_report.patches == []
    assert fix_report.status == "awaiting_fix_generation"

    # Verify the finding is preserved for future fix generation.
    assert len(fix_report.pending_findings) == 1
    assert fix_report.pending_findings[0].title == finding.title

    # No replacement code should be invented.
    assert source_file.read_text(
        encoding="utf-8"
    ) == 'print("Hello")\n'

    # Human approval remains required.
    assert result["human_approval_required"] is True

    # No changes should have been applied.
    assert result["changes_applied"] is False
