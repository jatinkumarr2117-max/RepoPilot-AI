
import pytest

from agents.fix_agent import CodeFixAgent
from schemas.code_fix_report import CodeChange
from schemas.finding import Finding


def create_finding(
    file_path="main.py",
    start_line=1,
    end_line=1,
    evidence='print("Hello")',
):
    return Finding(
        title="Potential issue",
        description="A test finding",
        language="Python",
        file_path=file_path,
        start_line=start_line,
        end_line=end_line,
        severity="Medium",
        evidence=evidence,
        recommendation="Review the output statement.",
        confidence=0.9,
    )



def test_fix_agent_generates_patch(tmp_path):

    source_file = tmp_path / "main.py"

    source_file.write_text(
        'print("Hello")\n',
        encoding="utf-8"
    )

    change = CodeChange(
        file_path="main.py",
        original_code='print("Hello")',
        proposed_code='print("Hello World")',
        reason="Improve the output message",
        finding_title="Incorrect output",
    )

    agent = CodeFixAgent()

    report = agent.prepare_fixes(
        str(tmp_path),
        [change],
    )

    assert report.total_changes == 1
    assert report.status == "ready_for_review"
    assert len(report.patches) == 1

    patch = report.patches[0]

    assert patch.file_path == "main.py"
    assert patch.original_code == 'print("Hello")'
    assert patch.proposed_code == 'print("Hello World")'
    assert "Hello World" in patch.diff

    # The original file must remain unchanged.
    assert source_file.read_text(
        encoding="utf-8"
    ) == 'print("Hello")\n'


def test_fix_agent_rejects_missing_original_code(tmp_path):

    (tmp_path / "main.py").write_text(
        'print("Hello")\n',
        encoding="utf-8"
    )

    change = CodeChange(
        file_path="main.py",
        original_code='print("Goodbye")',
        proposed_code='print("Hello Again")',
        reason="Test replacement",
    )

    agent = CodeFixAgent()

    with pytest.raises(ValueError, match="Original code not found"):
        agent.prepare_fixes(str(tmp_path), [change])


def test_fix_agent_rejects_ambiguous_original_code(tmp_path):

    (tmp_path / "main.py").write_text(
        'print("Hello")\nprint("Hello")\n',
        encoding="utf-8"
    )

    change = CodeChange(
        file_path="main.py",
        original_code='print("Hello")',
        proposed_code='print("Hello World")',
        reason="Test replacement",
    )

    agent = CodeFixAgent()

    with pytest.raises(ValueError, match="ambiguous"):
        agent.prepare_fixes(str(tmp_path), [change])


def test_fix_agent_rejects_path_outside_repository(tmp_path):

    change = CodeChange(
        file_path="../outside.py",
        original_code="old_code",
        proposed_code="new_code",
        reason="Test path validation",
    )

    agent = CodeFixAgent()

    with pytest.raises(ValueError, match="inside the repository"):
        agent.prepare_fixes(str(tmp_path), [change])


def test_fix_agent_handles_empty_changes(tmp_path):

    agent = CodeFixAgent()

    report = agent.prepare_fixes(
        str(tmp_path),
        [],
    )

    assert report.total_changes == 0
    assert report.patches == []
    assert report.status == "no_changes"


def test_fix_agent_accepts_finding_without_inventing_patch(tmp_path):

    source_file = tmp_path / "main.py"

    source_file.write_text(
        'print("Hello")\n',
        encoding="utf-8"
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

    # Source code must remain unchanged.
    assert source_file.read_text(
        encoding="utf-8"
    ) == 'print("Hello")\n'


def test_fix_agent_accepts_mixed_findings_and_code_changes(tmp_path):

    source_file = tmp_path / "main.py"

    source_file.write_text(
        'print("Hello")\nprint("Goodbye")\n',
        encoding="utf-8"
    )

    finding = create_finding()

    change = CodeChange(
        file_path="main.py",
        original_code='print("Goodbye")',
        proposed_code='print("Welcome")',
        reason="Improve the output",
    )

    agent = CodeFixAgent()

    report = agent.prepare_fixes(
        str(tmp_path),
        [finding, change],
    )

    assert report.total_changes == 1
    assert report.status == "ready_for_review"
    assert len(report.patches) == 1
    assert report.patches[0].proposed_code == 'print("Welcome")'


def test_fix_agent_rejects_invalid_finding_path(tmp_path):

    finding = create_finding(
        file_path="../outside.py"
    )

    agent = CodeFixAgent()

    with pytest.raises(ValueError):
        agent.prepare_fixes(
            str(tmp_path),
            [finding],
        )

def test_fix_agent_rejects_finding_with_mismatched_evidence(tmp_path):

    source_file = tmp_path / "main.py"

    source_file.write_text(
        'print("Hello")\n',
        encoding="utf-8",
    )

    finding = create_finding(
        evidence='print("Goodbye")'
    )

    agent = CodeFixAgent()

    with pytest.raises(ValueError, match="evidence"):
        agent.prepare_fixes(
            str(tmp_path),
            [finding],
        )


def test_fix_agent_rejects_finding_with_invalid_line_range(tmp_path):

    source_file = tmp_path / "main.py"

    source_file.write_text(
        'print("Hello")\n',
        encoding="utf-8",
    )

    finding = create_finding(
        end_line=5,
        evidence='print("Hello")',
    )

    agent = CodeFixAgent()

    with pytest.raises(ValueError, match="line range"):
        agent.prepare_fixes(
            str(tmp_path),
            [finding],
        )
