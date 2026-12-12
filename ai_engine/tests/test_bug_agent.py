
from agents.bug_agent import BugDetectionAgent
from schemas.finding import AnalysisResult, Finding


class FakeAnalysisEngine:

    def analyze_repository(self, repository_path):

        findings = [
            Finding(
                title="Critical issue",
                description="Test critical issue",
                language="Python",
                file_path="main.py",
                start_line=1,
                end_line=2,
                severity="Critical",
                evidence="Test evidence",
                recommendation="Review the code",
                confidence=0.95,
            ),
            Finding(
                title="High issue",
                description="Test high issue",
                language="Python",
                file_path="app.py",
                start_line=3,
                end_line=4,
                severity="High",
                evidence="Test evidence",
                recommendation="Review the code",
                confidence=0.90,
            ),
            Finding(
                title="Medium issue",
                description="Test medium issue",
                language="JavaScript",
                file_path="app.js",
                start_line=5,
                end_line=6,
                severity="Medium",
                evidence="Test evidence",
                recommendation="Review the code",
                confidence=0.80,
            ),
        ]

        return AnalysisResult(
            repository_path=repository_path,
            total_files_discovered=3,
            total_files_analyzed=3,
            total_files_skipped=0,
            findings=findings,
        )


def test_bug_agent_groups_findings_by_severity(tmp_path):

    agent = BugDetectionAgent(
        analysis_engine=FakeAnalysisEngine()
    )

    report = agent.detect_bugs(str(tmp_path))

    assert report.total_findings == 3

    assert report.severity_counts == {
        "Critical": 1,
        "High": 1,
        "Medium": 1,
        "Low": 0,
    }

    assert len(report.findings) == 3
    assert "3 potential issue(s)" in report.overview


def test_bug_agent_handles_no_findings(tmp_path):

    class EmptyAnalysisEngine:

        def analyze_repository(self, repository_path):

            return AnalysisResult(
                repository_path=repository_path,
                total_files_discovered=2,
                total_files_analyzed=2,
                total_files_skipped=0,
                findings=[],
            )

    agent = BugDetectionAgent(
        analysis_engine=EmptyAnalysisEngine()
    )

    report = agent.detect_bugs(str(tmp_path))

    assert report.total_findings == 0
    assert report.findings == []
    assert "No potential issues" in report.overview
    assert report.severity_counts["Critical"] == 0
