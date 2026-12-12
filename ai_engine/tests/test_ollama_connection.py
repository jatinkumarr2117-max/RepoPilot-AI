from llm.ollama_client import OllamaCodeClient


def test_ollama_generates_python_code():

    client = OllamaCodeClient()

    result = client.generate_fix(
        file_path="example.py",
        original_code="def add(a, b):\n    return a - b",
        finding_title="Incorrect addition",
        finding_description="The function subtracts instead of adding.",
        recommendation="Replace subtraction with addition.",
    )

    assert isinstance(result, str)
    assert result.strip()
    assert "return" in result
    assert "UNABLE_TO_FIX" not in result