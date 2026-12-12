
from analysis.default_registry import create_default_registry
from analysis.analysis_engine import AnalysisEngine


def test_c_and_cpp_are_registered():
    registry = create_default_registry()

    languages = registry.supported_languages()

    assert "C" in languages
    assert "C++" in languages


def test_c_and_cpp_repository_analysis(tmp_path):

    c_file = tmp_path / "main.c"
    c_file.write_text(
        "int main() {\n"
        "    gets(input);\n"
        "    return 0;\n"
        "}\n",
        encoding="utf-8"
    )

    cpp_file = tmp_path / "main.cpp"
    cpp_file.write_text(
        "int main() {\n"
        "    gets(input);\n"
        "    return 0;\n"
        "}\n",
        encoding="utf-8"
    )

    registry = create_default_registry()
    engine = AnalysisEngine(registry)

    result = engine.analyze_repository(str(tmp_path))

    assert result.total_files_analyzed == 2
    assert len(result.findings) == 2

    detected_languages = {
        finding.language for finding in result.findings
    }

    assert detected_languages == {"C", "C++"}
