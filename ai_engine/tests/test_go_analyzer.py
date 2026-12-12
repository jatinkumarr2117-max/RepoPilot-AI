from ingestion.repository_reader import SourceFile
from analysis.go_analyzer import GoAnalyzer


def create_source(content):
    return SourceFile(
        path="main.go",
        language="Go",
        content=content,
        size_bytes=len(content.encode("utf-8"))
    )


def test_detect_panic():

    analyzer = GoAnalyzer()

    source = create_source(
        'package main\n'
        'func main() {\n'
        '    panic("something went wrong")\n'
        '}\n'
    )

    findings = analyzer.analyze(source)

    assert len(findings) == 1
    assert findings[0].title == "Explicit panic call"
    assert findings[0].severity == "Medium"
    assert findings[0].start_line == 3


def test_clean_go_code():

    analyzer = GoAnalyzer()

    source = create_source(
        'package main\n'
        'func main() {\n'
        '    println("Hello")\n'
        '}\n'
    )

    findings = analyzer.analyze(source)

    assert findings == []


def test_ignore_panic_in_line_comment():

    analyzer = GoAnalyzer()

    source = create_source(
        'package main\n'
        '// panic("example")\n'
        'func main() {}\n'
    )

    findings = analyzer.analyze(source)

    assert findings == []