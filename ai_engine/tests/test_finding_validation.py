from agents.finding_adapter import FindingToCodeChangeAdapter
from schemas.finding import Finding


def create_finding(**overrides):
    data = {
        "title": "Potential issue",
        "description": "A test finding",
        "language": "Python",
        "file_path": "main.py",
        "start_line": 1,
        "end_line": 1,
        "severity": "Medium",
        "evidence": 'print("Hello")',
        "recommendation": "Review the output statement.",
        "confidence": 0.9,
    }

    data.update(overrides)

    return Finding(**data)


def test_valid_finding_extracts_original_code(tmp_path):

    source = 'print("Hello")\n'

    (tmp_path / "main.py").write_text(
        source,
        encoding="utf-8",
    )

    adapter = FindingToCodeChangeAdapter()

    finding = create_finding()

    original = adapter.extract_original_code(
        str(tmp_path),
        finding,
    )

    assert original == source


def test_finding_with_mismatched_evidence_is_rejected(tmp_path):

    (tmp_path / "main.py").write_text(
        'print("Hello")\n',
        encoding="utf-8",
    )

    adapter = FindingToCodeChangeAdapter()

    finding = create_finding(
        evidence='print("Goodbye")'
    )

    try:
        adapter.convert(
            str(tmp_path),
            finding,
        )
    except ValueError:
        pass
    else:
        raise AssertionError(
            "Mismatched evidence should be rejected."
        )


def test_finding_with_matching_evidence_is_accepted(tmp_path):

    (tmp_path / "main.py").write_text(
        'print("Hello")\n',
        encoding="utf-8",
    )

    adapter = FindingToCodeChangeAdapter()

    finding = create_finding(
        evidence='print("Hello")'
    )

    result = adapter.convert(
        str(tmp_path),
        finding,
    )

    assert result is None


def test_finding_with_missing_file_is_rejected(tmp_path):

    adapter = FindingToCodeChangeAdapter()

    finding = create_finding()

    try:
        adapter.extract_original_code(
            str(tmp_path),
            finding,
        )
    except FileNotFoundError:
        pass
    else:
        raise AssertionError(
            "A missing finding file should be rejected."
        )