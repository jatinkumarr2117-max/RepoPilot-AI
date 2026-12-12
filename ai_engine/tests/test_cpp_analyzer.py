
from ingestion.repository_reader import SourceFile
from analysis.cpp_analyzer import CAnalyzer, CppAnalyzer


def create_source(content, language):
    extension = ".c" if language == "C" else ".cpp"

    return SourceFile(
        path=f"sample{extension}",
        language=language,
        content=content,
        size_bytes=len(content.encode("utf-8"))
    )


def test_detect_unsafe_gets_in_c():
    analyzer = CAnalyzer()

    source = create_source(
        "#include <stdio.h>\n"
        "int main() {\n"
        "    gets(input);\n"
        "    return 0;\n"
        "}\n",
        "C"
    )

    findings = analyzer.analyze(source)

    assert len(findings) == 1
    assert findings[0].language == "C"
    assert findings[0].severity == "High"


def test_detect_unsafe_gets_in_cpp():
    analyzer = CppAnalyzer()

    source = create_source(
        "#include <iostream>\n"
        "int main() {\n"
        "    gets(input);\n"
        "    return 0;\n"
        "}\n",
        "C++"
    )

    findings = analyzer.analyze(source)

    assert len(findings) == 1
    assert findings[0].language == "C++"


def test_clean_c_code():
    analyzer = CAnalyzer()

    source = create_source(
        "#include <stdio.h>\n"
        "int main() {\n"
        "    printf(\"Hello\");\n"
        "    return 0;\n"
        "}\n",
        "C"
    )

    assert analyzer.analyze(source) == []


def test_ignore_gets_inside_full_line_comment():
    analyzer = CppAnalyzer()

    source = create_source(
        "// gets(input);\n"
        "int main() { return 0; }\n",
        "C++"
    )

    assert analyzer.analyze(source) == []
