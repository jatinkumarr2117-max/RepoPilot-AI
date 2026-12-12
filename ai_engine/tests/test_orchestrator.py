
from unittest.mock import Mock

import pytest

from orchestrator.engine import RepoPilotOrchestrator


@pytest.fixture
def mock_agents():
    repository_agent = Mock()
    bug_agent = Mock()
    fix_agent = Mock()
    testing_agent = Mock()
    review_agent = Mock()

    return (
        repository_agent,
        bug_agent,
        fix_agent,
        testing_agent,
        review_agent,
    )


def test_orchestrator_runs_all_agents(tmp_path, mock_agents):
    (
        repository_agent,
        bug_agent,
        fix_agent,
        testing_agent,
        review_agent,
    ) = mock_agents

    bug_report = Mock()
    bug_report.findings = []

    test_report = Mock()
    test_report.model_dump.return_value = {
        "execution_status": "not_executed",
        "message": "Tests planned but not executed",
    }

    review_report = Mock()

    repository_agent.analyze_repository.return_value = Mock()
    bug_agent.detect_bugs.return_value = bug_report
    fix_report = Mock()
    fix_report.repository_path = str(tmp_path)
    fix_report.patches = []

    fix_agent.prepare_fixes.return_value = fix_report
    testing_agent.plan_tests.return_value = test_report
    review_agent.review.return_value = review_report

    orchestrator = RepoPilotOrchestrator(
        repository_agent=repository_agent,
        bug_agent=bug_agent,
        fix_agent=fix_agent,
        testing_agent=testing_agent,
        review_agent=review_agent,
    )

    result = orchestrator.run(str(tmp_path))

    assert result["repository_report"] is not None
    assert result["bug_report"] is bug_report
    assert result["test_report"] is test_report
    assert result["review_report"] is review_report

    repository_agent.analyze_repository.assert_called_once()
    bug_agent.detect_bugs.assert_called_once()
    fix_agent.prepare_fixes.assert_called_once()
    testing_agent.plan_tests.assert_called_once()
    review_agent.review.assert_called_once()


def test_orchestrator_requires_valid_repository_path(
    mock_agents,
):
    orchestrator = RepoPilotOrchestrator(
        repository_agent=mock_agents[0],
        bug_agent=mock_agents[1],
        fix_agent=mock_agents[2],
        testing_agent=mock_agents[3],
        review_agent=mock_agents[4],
    )

    with pytest.raises(FileNotFoundError):
        orchestrator.run("non_existing_repository")


def test_orchestrator_rejects_file_as_repository(
    tmp_path,
    mock_agents,
):
    file_path = tmp_path / "example.txt"
    file_path.write_text("example", encoding="utf-8")

    orchestrator = RepoPilotOrchestrator(
        repository_agent=mock_agents[0],
        bug_agent=mock_agents[1],
        fix_agent=mock_agents[2],
        testing_agent=mock_agents[3],
        review_agent=mock_agents[4],
    )

    with pytest.raises(NotADirectoryError):
        orchestrator.run(str(file_path))


def test_orchestrator_never_applies_changes(
    tmp_path,
    mock_agents,
):
    (
        repository_agent,
        bug_agent,
        fix_agent,
        testing_agent,
        review_agent,
    ) = mock_agents

    bug_report = Mock()
    bug_report.findings = []

    test_report = Mock()
    test_report.model_dump.return_value = {
        "execution_status": "not_executed"
    }

    repository_agent.analyze_repository.return_value = Mock()
    bug_agent.detect_bugs.return_value = bug_report
    fix_report = Mock()
    fix_report.repository_path = str(tmp_path)
    fix_report.patches = []

    fix_agent.prepare_fixes.return_value = fix_report
    testing_agent.plan_tests.return_value = test_report
    review_agent.review.return_value = Mock()

    orchestrator = RepoPilotOrchestrator(
        repository_agent=repository_agent,
        bug_agent=bug_agent,
        fix_agent=fix_agent,
        testing_agent=testing_agent,
        review_agent=review_agent,
    )

    result = orchestrator.run(str(tmp_path))

    assert result["human_approval_required"] is True
    assert result["changes_applied"] is False
