
import pytest

from agents.testing_agent import TestingAgent
from schemas.code_fix_report import (
    CodeFixReport,
    PatchProposal,
)


def create_fix_report(file_path="main.py"):

    return CodeFixReport(
        repository_path="test_repository",
        total_changes=1,
        patches=[
            PatchProposal(
                file_path=file_path,
                finding_title="Test issue",
                reason="Test reason",
                original_code="old_code",
                proposed_code="new_code",
                diff="test diff",
            )
        ],
        status="ready_for_review",
    )


def test_testing_agent_discovers_and_selects_python_test(tmp_path):

    (tmp_path / "main.py").write_text(
        "print('Hello')",
        encoding="utf-8",
    )

    tests_dir = tmp_path / "tests"
    tests_dir.mkdir()

    (tests_dir / "test_main.py").write_text(
        "def test_main(): pass",
        encoding="utf-8",
    )

    (tests_dir / "test_other.py").write_text(
        "def test_other(): pass",
        encoding="utf-8",
    )

    agent = TestingAgent()

    report = agent.plan_tests(
        str(tmp_path),
        create_fix_report(),
    )

    assert report.total_patch_files == 1
    assert "tests/test_main.py" in report.discovered_test_files
    assert "tests/test_main.py" in report.selected_test_files
    assert "tests/test_other.py" not in report.selected_test_files
    assert any("pytest" in command for command in report.suggested_commands)
    assert report.execution_status == "not_executed"


def test_testing_agent_uses_all_tests_when_no_name_match(tmp_path):

    tests_dir = tmp_path / "tests"
    tests_dir.mkdir()

    (tests_dir / "test_project.py").write_text(
        "def test_project(): pass",
        encoding="utf-8",
    )

    agent = TestingAgent()

    report = agent.plan_tests(
        str(tmp_path),
        create_fix_report("unknown.py"),
    )

    assert report.selected_test_files == [
        "tests/test_project.py"
    ]


def test_testing_agent_handles_no_test_files(tmp_path):

    agent = TestingAgent()

    report = agent.plan_tests(
        str(tmp_path),
        create_fix_report(),
    )

    assert report.discovered_test_files == []
    assert report.selected_test_files == []
    assert report.execution_status == "not_executed"
    assert any("pytest" in command for command in report.suggested_commands)


def test_testing_agent_rejects_invalid_repository(tmp_path):

    agent = TestingAgent()

    invalid_path = tmp_path / "missing"

    with pytest.raises(FileNotFoundError):
        agent.plan_tests(
            str(invalid_path),
            create_fix_report(),
        )


def test_testing_agent_ignores_virtual_environment(tmp_path):

    venv_tests = tmp_path / ".venv" / "tests"
    venv_tests.mkdir(parents=True)

    (venv_tests / "test_main.py").write_text(
        "def test_main(): pass",
        encoding="utf-8",
    )

    agent = TestingAgent()

    report = agent.plan_tests(
        str(tmp_path),
        create_fix_report(),
    )

    assert report.discovered_test_files == []
