from analysis.go_analyzer import GoAnalyzer
from analysis.analyzer_registry import AnalyzerRegistry

from analysis.python_analyzer import PythonAnalyzer

from analysis.javascript_analyzer import (
    JavaScriptAnalyzer,
    TypeScriptAnalyzer
)

from analysis.cpp_analyzer import (
    CAnalyzer,
    CppAnalyzer
)

from analysis.java_analyzer import JavaAnalyzer


def create_default_registry() -> AnalyzerRegistry:
    registry = AnalyzerRegistry()

    registry.register(PythonAnalyzer())
    registry.register(JavaScriptAnalyzer())
    registry.register(TypeScriptAnalyzer())
    registry.register(CAnalyzer())
    registry.register(CppAnalyzer())
    registry.register(JavaAnalyzer())
    registry.register(GoAnalyzer())

    return registry
