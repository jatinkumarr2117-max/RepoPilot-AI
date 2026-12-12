
import pytest

from analysis.base_analyzer import BaseAnalyzer
from analysis.analyzer_registry import AnalyzerRegistry
from ingestion.repository_reader import SourceFile


class DummyPythonAnalyzer(BaseAnalyzer):

    @property
    def language(self) -> str:
        return "Python"

    def analyze(self, source_file: SourceFile):
        return []


def test_register_analyzer():
    registry = AnalyzerRegistry()
    analyzer = DummyPythonAnalyzer()

    registry.register(analyzer)

    assert registry.get_analyzer("Python") is analyzer


def test_supported_languages():
    registry = AnalyzerRegistry()
    registry.register(DummyPythonAnalyzer())

    assert "Python" in registry.supported_languages()


def test_unknown_language():
    registry = AnalyzerRegistry()

    assert registry.get_analyzer("Java") is None


def test_analyze_without_registered_analyzer():
    registry = AnalyzerRegistry()

    source_file = SourceFile(
        path="Main.java",
        language="Java",
        content="class Main {}",
        size_bytes=14
    )

    with pytest.raises(ValueError):
        registry.analyze_file(source_file)
