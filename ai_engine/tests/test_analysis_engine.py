
from analysis.analysis_engine import AnalysisEngine
from analysis.analyzer_registry import AnalyzerRegistry
from analysis.python_analyzer import PythonAnalyzer


def test_analysis_engine_detects_bugs(tmp_path):

    # Create a temporary sample repository.
    sample_file = tmp_path / "sample.py"

    sample_file.write_text(
        "try:\n"
        "    print('Hello')\n"
        "except:\n"
        "    print('Error')\n",
        encoding="utf-8"
    )

    # Register the Python analyzer.
    registry = AnalyzerRegistry()
    registry.register(PythonAnalyzer())

    # Run the complete analysis pipeline.
    engine = AnalysisEngine(registry)

    result = engine.analyze_repository(str(tmp_path))

    assert result.total_files_analyzed == 1
    assert len(result.findings) == 1
    assert result.findings[0].title == "Bare except clause"


def test_analysis_engine_clean_repository(tmp_path):

    sample_file = tmp_path / "clean.py"

    sample_file.write_text(
        "def greet():\n"
        "    print('Hello')\n",
        encoding="utf-8"
    )

    registry = AnalyzerRegistry()
    registry.register(PythonAnalyzer())

    engine = AnalysisEngine(registry)

    result = engine.analyze_repository(str(tmp_path))

    assert result.total_files_analyzed == 1
    assert result.findings == []
