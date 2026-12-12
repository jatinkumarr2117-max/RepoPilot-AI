
from agents.fix_agent import CodeFixAgent

from schemas.finding import Finding
from schemas.code_fix_report import CodeChange


def create_finding():
    return Finding(
        title="Potential issue",
        description="A test finding",
        language="Python",
        file_path="main.py",
        start_line=1,
        end_line=1,
        severity="Medium",
        evidence='print("Hello")',
        recommendation="Review the output statement.",
        confidence=0.9,
    )


def test_pending_finding_is_preserved(tmp_path):

    source_file = tmp_path / "main.py"

    source_file.write_text(
        'print("Hello")\n',
        encoding="utf-8",
    )

    finding = create_finding()

    agent = CodeFixAgent()

    report = agent.prepare_fixes(
        str(tmp_path),
        [finding],
    )

    assert report.total_changes == 0
    assert report.patches == []
    assert report.status == "awaiting_fix_generation"

    assert len(report.pending_findings) == 1
    assert report.pending_findings[0].title == finding.title

    assert source_file.read_text(
        encoding="utf-8"
    ) == 'print("Hello")\n'


def test_pending_findings_and_patches_can_coexist(tmp_path):

    source_file = tmp_path / "main.py"

    source_file.write_text(
        'print("Hello")\nprint("Goodbye")\n',
        encoding="utf-8",
    )

    finding = create_finding()

    change = CodeChange(
        file_path="main.py",
        original_code='print("Goodbye")',
        proposed_code='print("Welcome")',
        reason="Improve the output",
        finding_title="Output improvement",
    )

    agent = CodeFixAgent()

    report = agent.prepare_fixes(
        str(tmp_path),
        [finding, change],
    )

    assert report.total_changes == 1
    assert len(report.patches) == 1
    assert len(report.pending_findings) == 1
    assert report.status == "ready_for_review"


def test_empty_report_has_no_pending_findings(tmp_path):

    agent = CodeFixAgent()

    report = agent.prepare_fixes(
        str(tmp_path),
        [],
    )

    assert report.total_changes == 0
    assert report.patches == []
    assert report.pending_findings == []
    assert report.status == "no_changes"
