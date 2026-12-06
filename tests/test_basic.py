
from execution.sandbox import (
    check_repository,
    run_repository_tests,
)


def test_existing_directory_is_found(tmp_path):
    assert check_repository(tmp_path) == "Repository found!"


def test_missing_directory_is_not_found(tmp_path):
    missing = tmp_path / "missing"

    assert check_repository(missing) == "Repository not found!"


def test_file_is_not_a_repository(tmp_path):
    file_path = tmp_path / "example.txt"
    file_path.write_text("test")

    assert check_repository(file_path) == "Repository not found!"


def test_repository_without_tests_returns_no_tests(tmp_path):
    result = run_repository_tests(tmp_path)

    assert result["status"] == "no_tests"


def test_invalid_repository_returns_error(tmp_path):
    missing = tmp_path / "missing"

    result = run_repository_tests(missing)

    assert result["status"] == "invalid_repository"
