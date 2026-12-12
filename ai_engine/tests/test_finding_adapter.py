
import pytest

from agents.finding_adapter import FindingToCodeChangeAdapter
from schemas.finding import Finding


def create_finding(
    file_path="example.py",
    start_line=1,
    end_line=1,
    evidence="print('hello')",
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
        recommendation="Review and correct this code.",
        confidence=0.9,
    )


def test_extract_original_code(tmp_path):
    file_path = tmp_path / "example.py"

    file_path.write_text(
        "print('hello')\nprint('world')\n",
        encoding="utf-8",
    )

    finding = create_finding(
        start_line=1,
        end_line=2,
        evidence="print('hello')",
    )

    adapter = FindingToCodeChangeAdapter()

    original_code = adapter.extract_original_code(
        str(tmp_path),
        finding,
    )

    assert original_code == (
        "print('hello')\nprint('world')\n"
    )


def test_convert_without_proposed_code_returns_none(tmp_path):
    file_path = tmp_path / "example.py"

    file_path.write_text(
        "print('hello')\n",
        encoding="utf-8",
    )

    finding = create_finding()

    adapter = FindingToCodeChangeAdapter()

    result = adapter.convert(
        repository_path=str(tmp_path),
        finding=finding,
    )

    assert result is None


def test_convert_with_proposed_code_creates_code_change(tmp_path):
    file_path = tmp_path / "example.py"

    file_path.write_text(
        "print('hello')\n",
        encoding="utf-8",
    )

    finding = create_finding()

    adapter = FindingToCodeChangeAdapter()

    result = adapter.convert(
        repository_path=str(tmp_path),
        finding=finding,
        proposed_code="print('hello world')\n",
    )

    assert result is not None
    assert result.file_path == "example.py"
    assert result.original_code == "print('hello')\n"
    assert result.proposed_code == "print('hello world')\n"
    assert result.finding_title == "Potential issue"


def test_reject_path_outside_repository(tmp_path):
    outside_file = tmp_path.parent / "outside.py"

    outside_file.write_text(
        "print('outside')\n",
        encoding="utf-8",
    )

    finding = create_finding(
        file_path="../outside.py",
    )

    adapter = FindingToCodeChangeAdapter()

    with pytest.raises(ValueError):
        adapter.extract_original_code(
            str(tmp_path),
            finding,
        )


def test_reject_invalid_line_range(tmp_path):
    file_path = tmp_path / "example.py"

    file_path.write_text(
        "print('hello')\n",
        encoding="utf-8",
    )

    finding = create_finding(
        start_line=1,
        end_line=5,
    )

    adapter = FindingToCodeChangeAdapter()

    with pytest.raises(ValueError):
        adapter.extract_original_code(
            str(tmp_path),
            finding,
        )
