
from analysis.analysis_engine import AnalysisEngine
from analysis.default_registry import create_default_registry
from schemas.bug_report import BugReport


class BugDetectionAgent:

    def __init__(
        self,
        analysis_engine: AnalysisEngine | None = None
    ):
        if analysis_engine is None:
            registry = create_default_registry()
            analysis_engine = AnalysisEngine(registry)

        self.analysis_engine = analysis_engine

    def detect_bugs(
        self,
        repository_path: str
    ) -> BugReport:

        # Analyze the repository using the existing engine
        analysis_result = self.analysis_engine.analyze_repository(
            repository_path
        )

        findings = analysis_result.findings

        # Count findings according to severity
        severity_counts = {
            "Critical": 0,
            "High": 0,
            "Medium": 0,
            "Low": 0,
        }

        for finding in findings:
            severity_counts[finding.severity] += 1

        # Generate a summary
        total_findings = len(findings)

        if total_findings == 0:
            overview = "No potential issues were detected."
        else:
            overview = (
                f"Detected {total_findings} potential issue(s): "
                f"{severity_counts['Critical']} Critical, "
                f"{severity_counts['High']} High, "
                f"{severity_counts['Medium']} Medium, "
                f"{severity_counts['Low']} Low."
            )

        return BugReport(
            repository_path=analysis_result.repository_path,
            overview=overview,
            total_findings=total_findings,
            severity_counts=severity_counts,
            findings=findings,
        )
