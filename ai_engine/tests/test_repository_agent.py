
import pytest

from agents.repository_agent import RepositoryAnalystAgent


def test_repository_agent_generates_report(tmp_path):

    (tmp_path / "main.py").write_text(
        'def greet():\n    return "Hello"\n',
        encoding="utf-8"
    )

    (tmp_path / "app.js").write_text(
        'const message = "Hello";\n',
        encoding="utf-8"
    )

    (tmp_path / "Main.kt").write_text(
        'fun main() {}\n',
        encoding="utf-8"
    )

    agent = RepositoryAnalystAgent()

    report = agent.analyze_repository(str(tmp_path))

    assert report.total_source_files == 3
    assert report.total_files_analyzed == 2
    assert report.total_files_skipped == 1

    assert report.languages_detected["Python"] == 1
    assert report.languages_detected["JavaScript"] == 1
    assert report.languages_detected["Kotlin"] == 1

    assert len(report.files) == 3
    assert isinstance(report.overview, str)
    assert report.repository_path == str(tmp_path.resolve())


def test_repository_agent_rejects_invalid_path(tmp_path):

    invalid_path = tmp_path / "does_not_exist"

    agent = RepositoryAnalystAgent()

    with pytest.raises(FileNotFoundError):
        agent.analyze_repository(str(invalid_path))
