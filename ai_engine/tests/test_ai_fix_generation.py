from agents.fix_agent import CodeFixAgent
from schemas.finding import Finding


class FakeLLMClient:

    def generate_fix(
        self,
        file_path,
        original_code,
        finding_title,
        finding_description,
        recommendation,
    ):
        return "def add(a, b):\n    return a + b"


def test_ai_generates_patch_without_modifying_file(tmp_path):

    source = tmp_path / "main.py"

    original = "def add(a, b):\n    return a - b\n"

    source.write_text(original, encoding="utf-8")

    finding = Finding(
        title="Incorrect addition",
        description="The function subtracts instead of adding.",
        language="Python",
        file_path="main.py",
        start_line=1,
        end_line=2,
        severity="High",
        evidence="return a - b",
        recommendation="Replace subtraction with addition.",
        confidence=0.95,
    )

    agent = CodeFixAgent(
        llm_client=FakeLLMClient(),
        enable_llm=True,
    )

    report = agent.prepare_fixes(
        str(tmp_path),
        [finding],
    )

    assert report.total_changes == 1
    assert report.status == "ready_for_review"
    assert len(report.patches) == 1

    assert "return a + b" in report.patches[0].proposed_code

    # AI must not modify the original file.
    assert source.read_text(encoding="utf-8") == original