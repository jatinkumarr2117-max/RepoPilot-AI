
from ingestion.repository_reader import SourceFile
from analysis.python_analyzer import PythonAnalyzer


def create_source(content):
    return SourceFile(
        path="sample.py",
        language="Python",
        content=content,
        size_bytes=len(content.encode("utf-8"))
    )


def test_detect_bare_except():
    analyzer = PythonAnalyzer()

    source = create_source(
        "try:\n"
        "    print('Hello')\n"
        "except:\n"
        "    print('Error')\n"
    )

    findings = analyzer.analyze(source)

    assert len(findings) == 1
    assert findings[0].title == "Bare except clause"
    assert findings[0].severity == "Medium"


def test_detect_syntax_error():
    analyzer = PythonAnalyzer()

    source = create_source(
        "def greet(\n"
        "    print('Hello')\n"
    )

    findings = analyzer.analyze(source)

    assert len(findings) == 1
    assert findings[0].title == "Python syntax error"


def test_clean_python_code():
    analyzer = PythonAnalyzer()

    source = create_source(
        "def greet():\n"
        "    print('Hello')\n"
    )

    findings = analyzer.analyze(source)

    assert findings == []
