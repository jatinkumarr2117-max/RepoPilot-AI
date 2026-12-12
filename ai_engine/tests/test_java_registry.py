
from analysis.default_registry import create_default_registry
from analysis.analysis_engine import AnalysisEngine


def test_java_is_registered():
    registry = create_default_registry()

    assert "Java" in registry.supported_languages()


def test_java_repository_analysis(tmp_path):

    java_file = tmp_path / "Main.java"

    java_file.write_text(
        'String first = "Hello";\n'
        'String second = "World";\n'
        'if (first == second) {\n'
        '    System.out.println("Match");\n'
        '}\n',
        encoding="utf-8"
    )

    registry = create_default_registry()
    engine = AnalysisEngine(registry)

    result = engine.analyze_repository(str(tmp_path))

    assert result.total_files_analyzed == 1
    assert len(result.findings) == 1
    assert result.findings[0].language == "Java"
    assert result.findings[0].title == (
        "Possible incorrect String comparison"
    )


def test_all_six_languages_registered():
    registry = create_default_registry()

    expected_languages = {
        "Python",
        "JavaScript",
        "TypeScript",
        "C",
        "C++",
        "Java",
        "Go"
    }

    assert set(registry.supported_languages()) == expected_languages
