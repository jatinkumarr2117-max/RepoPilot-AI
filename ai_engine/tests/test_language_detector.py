
from analysis.language_detector import LanguageDetector


def test_python_detection():
    assert (
        LanguageDetector.detect_file_language("main.py")
        == "Python"
    )


def test_javascript_detection():
    assert (
        LanguageDetector.detect_file_language("app.js")
        == "JavaScript"
    )


def test_cpp_detection():
    assert (
        LanguageDetector.detect_file_language("main.cpp")
        == "C++"
    )


def test_java_detection():
    assert (
        LanguageDetector.detect_file_language("Main.java")
        == "Java"
    )


def test_unknown_language():
    assert (
        LanguageDetector.detect_file_language("file.xyz")
        == "Unknown"
    )


def test_supported_language():
    assert LanguageDetector.is_supported("app.ts")


def test_unsupported_language():
    assert not LanguageDetector.is_supported("file.xyz")
