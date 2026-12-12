
from schemas.finding import Finding, AnalysisResult


def test_finding_schema():

    finding = Finding(
        title="Undefined variable",
        description="A variable is used without being defined.",
        language="Python",
        file_path="main.py",
        start_line=5,
        end_line=5,
        severity="High",
        evidence="print(total)",
        recommendation="Define total before using it.",
        confidence=0.95
    )

    assert finding.language == "Python"
    assert finding.severity == "High"
    assert finding.confidence == 0.95


def test_analysis_result():

   result = AnalysisResult(
    repository_path="sample_project",
    total_files_discovered=5,
    total_files_analyzed=5,
    total_files_skipped=0,
    findings=[]
)