
import pytest

from git import Repo

from git_integration.repository_analyzer import GitRepositoryAnalyzer


def create_git_repository(path):

    repo = Repo.init(path)

    repo.config_writer().set_value(
        "user",
        "name",
        "RepoPilot Test",
    ).release()

    repo.config_writer().set_value(
        "user",
        "email",
        "test@example.com",
    ).release()

    return repo


def create_committed_repository(path):

    repo = create_git_repository(path)

    source = path / "example.py"
    source.write_text("print('old')", encoding="utf-8")

    repo.index.add(["example.py"])
    repo.index.commit("Initial commit")

    return repo


def test_analyzer_detects_git_repository(tmp_path):

    create_git_repository(tmp_path)

    report = GitRepositoryAnalyzer().analyze(str(tmp_path))

    assert report.is_git_repository is True
    assert report.repository_path == str(tmp_path.resolve())


def test_analyzer_detects_current_branch(tmp_path):

    repo = create_committed_repository(tmp_path)

    report = GitRepositoryAnalyzer().analyze(str(tmp_path))

    assert report.current_branch == repo.active_branch.name


def test_analyzer_detects_latest_commit(tmp_path):

    repo = create_committed_repository(tmp_path)

    report = GitRepositoryAnalyzer().analyze(str(tmp_path))

    assert report.current_commit == repo.head.commit.hexsha


def test_analyzer_detects_untracked_files(tmp_path):

    create_git_repository(tmp_path)

    source = tmp_path / "new_file.py"
    source.write_text("print('hello')", encoding="utf-8")

    report = GitRepositoryAnalyzer().analyze(str(tmp_path))

    assert "new_file.py" in report.untracked_files
    assert report.is_dirty is True
    assert report.has_uncommitted_changes is True


def test_analyzer_detects_modified_files(tmp_path):

    create_committed_repository(tmp_path)

    source = tmp_path / "example.py"
    source.write_text("print('modified')", encoding="utf-8")

    report = GitRepositoryAnalyzer().analyze(str(tmp_path))

    assert "example.py" in report.modified_files
    assert "example.py" in report.unstaged_files
    assert report.has_uncommitted_changes is True


def test_analyzer_detects_staged_files(tmp_path):

    repo = create_committed_repository(tmp_path)

    source = tmp_path / "example.py"
    source.write_text("print('staged')", encoding="utf-8")

    repo.index.add(["example.py"])

    report = GitRepositoryAnalyzer().analyze(str(tmp_path))

    assert "example.py" in report.staged_files
    assert report.has_uncommitted_changes is True


def test_analyzer_rejects_non_git_directory(tmp_path):

    with pytest.raises(ValueError, match="Not a Git repository"):
        GitRepositoryAnalyzer().analyze(str(tmp_path))


def test_analyzer_rejects_missing_path(tmp_path):

    missing = tmp_path / "missing"

    with pytest.raises(FileNotFoundError):
        GitRepositoryAnalyzer().analyze(str(missing))


def test_analyzer_rejects_file_path(tmp_path):

    source = tmp_path / "example.py"
    source.write_text("print('hello')", encoding="utf-8")

    with pytest.raises(NotADirectoryError):
        GitRepositoryAnalyzer().analyze(str(source))
