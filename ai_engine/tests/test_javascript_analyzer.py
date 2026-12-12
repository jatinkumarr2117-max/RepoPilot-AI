
from ingestion.repository_reader import SourceFile
from analysis.javascript_analyzer import (
    JavaScriptAnalyzer,
    TypeScriptAnalyzer
)


def create_source(content, language="JavaScript"):
    return SourceFile(
        path="sample.js",
        language=language,
        content=content,
        size_bytes=len(content.encode("utf-8"))
    )


def test_detect_javascript_debugger():
    analyzer = JavaScriptAnalyzer()

    source = create_source(
        "function greet() {\n"
        "    debugger;\n"
        "    console.log('Hello');\n"
        "}\n"
    )

    findings = analyzer.analyze(source)

    assert len(findings) == 1
    assert findings[0].title == "Debugger statement left in source"
    assert findings[0].start_line == 2


def test_detect_typescript_debugger():
    analyzer = TypeScriptAnalyzer()

    source = create_source(
        "function greet(): void {\n"
        "    debugger;\n"
        "}\n",
        language="TypeScript"
    )

    findings = analyzer.analyze(source)

    assert len(findings) == 1
    assert findings[0].language == "TypeScript"


def test_clean_javascript_code():
    analyzer = JavaScriptAnalyzer()

    source = create_source(
        "function greet() {\n"
        "    console.log('Hello');\n"
        "}\n"
    )

    assert analyzer.analyze(source) == []


def test_ignore_commented_debugger():
    analyzer = JavaScriptAnalyzer()

    source = create_source(
        "// debugger;\n"
        "/* debugger; */\n"
        "console.log('Hello');\n"
    )

    assert analyzer.analyze(source) == []
