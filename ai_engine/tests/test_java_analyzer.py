
from ingestion.repository_reader import SourceFile
from analysis.java_analyzer import JavaAnalyzer


def create_source(content):
    return SourceFile(
        path="Main.java",
        language="Java",
        content=content,
        size_bytes=len(content.encode("utf-8"))
    )


def test_detect_string_comparison():
    analyzer = JavaAnalyzer()

    source = create_source(
        'String first = "Hello";\n'
        'String second = "World";\n'
        'if (first == second) {\n'
        '    System.out.println("Match");\n'
        '}\n'
    )

    findings = analyzer.analyze(source)

    assert len(findings) == 1
    assert findings[0].language == "Java"
    assert findings[0].severity == "Medium"
    assert findings[0].start_line == 3


def test_clean_java_code():
    analyzer = JavaAnalyzer()

    source = create_source(
        'String first = "Hello";\n'
        'String second = "Hello";\n'
        'if (first.equals(second)) {\n'
        '    System.out.println("Match");\n'
        '}\n'
    )

    assert analyzer.analyze(source) == []


def test_ignore_integer_comparison():
    analyzer = JavaAnalyzer()

    source = create_source(
        "int first = 10;\n"
        "int second = 20;\n"
        "if (first == second) {\n"
        '    System.out.println("Match");\n'
        "}\n"
    )

    assert analyzer.analyze(source) == []
