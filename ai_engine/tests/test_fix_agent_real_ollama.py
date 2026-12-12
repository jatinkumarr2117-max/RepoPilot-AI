import ast
import pytest

from agents.fix_agent import CodeFixAgent
from schemas.finding import Finding


@pytest.mark.ollama
def test_real_ollama_generates_fix_without_modifying_source(tmp_path):

    source_file = tmp_path / "main.py"

    original_code = 'pritn("Hello")\n'

    source_file.write_text(
        original_code,
        encoding="utf-8",
    )

    finding = Finding(
        title="Misspelled Python function",
        description="The code uses pritn instead of print.",
        language="Python",
        file_path="main.py",
        start_line=1,
        end_line=1,
        severity="High",
        evidence='pritn("Hello")',
        recommendation=(
            "Correct the misspelled Python built-in "
            "function name from pritn to print."
        ),
        confidence=0.99,
    )

    agent = CodeFixAgent(enable_llm=True)

    report = agent.prepare_fixes(
        str(tmp_path),
        [finding],
    )

    print("\nREAL OLLAMA RESULT:")
    print("Status:", report.status)

    if report.patches:
        print("Generated code:")
        print(report.patches[0].proposed_code)

    assert report.total_changes == 1
    assert report.status == "ready_for_review"
    assert len(report.patches) == 1

    patch = report.patches[0]

    assert patch.original_code == original_code
    assert patch.proposed_code != original_code

    ast.parse(patch.proposed_code)

    assert source_file.read_text(
        encoding="utf-8"
    ) == original_code