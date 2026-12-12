import pytest

from agents.fix_agent import CodeFixAgent
from schemas.finding import Finding


class MockLLMClient:

    def __init__(self, response=None, error=None):
        self.response = response
        self.error = error
        self.called = False

    def generate_fix(self, **kwargs):
        self.called = True

        if self.error:
            raise self.error

        return self.response


def create_finding():

    return Finding(
        title="Potential issue",
        description="Improve the output message.",
        language="Python",
        file_path="main.py",
        start_line=1,
        end_line=1,
        severity="Medium",
        evidence='print("Hello")',
        recommendation="Change the output message.",
        confidence=0.9,
    )


def test_llm_successfully_generates_patch(tmp_path):

    source_file = tmp_path / "main.py"

    original_code = 'print("Hello")\n'

    source_file.write_text(
        original_code,
        encoding="utf-8",
    )

    mock_llm = MockLLMClient(
        response='print("Hello World")'
    )

    agent = CodeFixAgent(
        llm_client=mock_llm,
        enable_llm=True,
    )

    report = agent.prepare_fixes(
        str(tmp_path),
        [create_finding()],
    )

    assert mock_llm.called is True

    assert report.total_changes == 1

    assert report.status == "ready_for_review"

    assert len(report.patches) == 1

    patch = report.patches[0]

    assert patch.file_path == "main.py"

    assert patch.original_code == 'print("Hello")\n'

    assert patch.proposed_code == 'print("Hello World")'

    assert patch.diff

    # The original file must remain unchanged.
    assert source_file.read_text(
        encoding="utf-8"
    ) == original_code


def test_llm_failure_does_not_generate_patch(tmp_path):

    source_file = tmp_path / "main.py"

    original_code = 'print("Hello")\n'

    source_file.write_text(
        original_code,
        encoding="utf-8",
    )

    mock_llm = MockLLMClient(
        error=RuntimeError("Mock LLM connection failed")
    )

    agent = CodeFixAgent(
        llm_client=mock_llm,
        enable_llm=True,
    )

    finding = create_finding()

    report = agent.prepare_fixes(
        str(tmp_path),
        [finding],
    )

    assert mock_llm.called is True

    assert report.total_changes == 0

    assert report.patches == []

    assert report.status == "awaiting_fix_generation"

    assert report.pending_findings == [finding]

    assert source_file.read_text(
        encoding="utf-8"
    ) == original_code


@pytest.mark.parametrize(
    "generated_code",
    [
        "",
        "   ",
        'print("Hello")\n',
    ],
)
def test_invalid_llm_output_does_not_generate_patch(
    tmp_path,
    generated_code,
):

    source_file = tmp_path / "main.py"

    original_code = 'print("Hello")\n'

    source_file.write_text(
        original_code,
        encoding="utf-8",
    )

    mock_llm = MockLLMClient(
        response=generated_code
    )

    agent = CodeFixAgent(
        llm_client=mock_llm,
        enable_llm=True,
    )

    finding = create_finding()

    report = agent.prepare_fixes(
        str(tmp_path),
        [finding],
    )

    assert mock_llm.called is True

    assert report.total_changes == 0

    assert report.patches == []

    assert report.status == "awaiting_fix_generation"

    assert report.pending_findings == [finding]

    # Invalid output must never modify the source file.
    assert source_file.read_text(
        encoding="utf-8"
    ) == original_code


def test_generated_patch_is_only_a_proposal(tmp_path):

    source_file = tmp_path / "main.py"

    original_code = 'print("Hello")\n'

    source_file.write_text(
        original_code,
        encoding="utf-8",
    )

    mock_llm = MockLLMClient(
        response='print("Fixed")'
    )

    agent = CodeFixAgent(
        llm_client=mock_llm,
        enable_llm=True,
    )

    report = agent.prepare_fixes(
        str(tmp_path),
        [create_finding()],
    )

    assert len(report.patches) == 1

    # A proposal must not automatically apply itself.
    assert source_file.read_text(
        encoding="utf-8"
    ) == original_code

    assert report.patches[0].proposed_code == 'print("Fixed")'