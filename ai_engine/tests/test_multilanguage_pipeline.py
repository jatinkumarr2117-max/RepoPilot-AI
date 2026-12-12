
from analysis.analysis_engine import AnalysisEngine
from analysis.default_registry import create_default_registry


def test_default_registry_languages():
    registry = create_default_registry()

    languages = registry.supported_languages()

    assert "Python" in languages
    assert "JavaScript" in languages
    assert "TypeScript" in languages


def test_multilanguage_repository(tmp_path):

    # Create a Python file
    (tmp_path / "main.py").write_text(
        "try:\n"
        "    print('Hello')\n"
        "except:\n"
        "    print('Error')\n",
        encoding="utf-8"
    )

    # Create a JavaScript file
    (tmp_path / "app.js").write_text(
        "function greet() {\n"
        "    debugger;\n"
        "}\n",
        encoding="utf-8"
    )

    # Create a TypeScript file
    (tmp_path / "app.ts").write_text(
        "function greet(): void {\n"
        "    debugger;\n"
        "}\n",
        encoding="utf-8"
    )

    registry = create_default_registry()
    engine = AnalysisEngine(registry)

    result = engine.analyze_repository(str(tmp_path))

    assert result.total_files_analyzed == 3
    assert len(result.findings) == 3

    detected_languages = {
        finding.language for finding in result.findings
    }

    assert detected_languages == {
        "Python",
        "JavaScript",
        "TypeScript"
    }


def test_unsupported_language_is_skipped(tmp_path):

    # Rust is recognized by the Repository Reader,
    # but its analyzer has not been implemented yet.
    (tmp_path / "main.rs").write_text(
        'fn main() {\n'
        '    println!("Hello");\n'
        '}\n',
        encoding="utf-8"
    )

    registry = create_default_registry()
    engine = AnalysisEngine(registry)

    result = engine.analyze_repository(str(tmp_path))

    assert result.total_files_discovered == 1
    assert result.total_files_analyzed == 0
    assert result.total_files_skipped == 1
    assert result.findings == []