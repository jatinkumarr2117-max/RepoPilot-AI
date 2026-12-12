
from git import Repo

from git_integration.diff_analyzer import GitDiffAnalyzer


def initialize_repository(path):
    repo = Repo.init(path)

    repo.config_writer().set_value(
        "user", "name", "RepoPilot Test"
    ).release()

    repo.config_writer().set_value(
        "user", "email", "test@example.com"
    ).release()

    return repo


def create_initial_commit(repo, path, filename="example.py"):
    file_path = path / filename
    file_path.write_text("old content", encoding="utf-8")

    repo.index.add([filename])
    return repo.index.commit("Initial commit")


def test_analyzer_detects_modified_file(tmp_path):
    repo = initialize_repository(tmp_path)

    first_commit = create_initial_commit(repo, tmp_path)

    file_path = tmp_path / "example.py"
    file_path.write_text("new content", encoding="utf-8")

    repo.index.add(["example.py"])
    repo.index.commit("Update example")

    report = GitDiffAnalyzer().analyze(
        str(tmp_path),
        base_commit=first_commit.hexsha,
    )

    assert report.has_changes is True
    assert "example.py" in report.modified_files
    assert report.total_changed_files == 1
    assert report.diff_text


def test_analyzer_detects_added_file(tmp_path):
    repo = initialize_repository(tmp_path)

    first_commit = create_initial_commit(repo, tmp_path)

    new_file = tmp_path / "new.py"
    new_file.write_text("new content", encoding="utf-8")

    repo.index.add(["new.py"])
    repo.index.commit("Add new file")

    report = GitDiffAnalyzer().analyze(
        str(tmp_path),
        base_commit=first_commit.hexsha,
    )

    assert "new.py" in report.added_files
    assert report.has_changes is True


def test_analyzer_detects_deleted_file(tmp_path):
    repo = initialize_repository(tmp_path)

    first_commit = create_initial_commit(repo, tmp_path)

    file_path = tmp_path / "example.py"
    file_path.unlink()

    repo.index.remove(["example.py"])
    repo.index.commit("Delete file")

    report = GitDiffAnalyzer().analyze(
        str(tmp_path),
        base_commit=first_commit.hexsha,
    )

    assert "example.py" in report.deleted_files


def test_analyzer_returns_empty_diff_for_same_commit(tmp_path):
    repo = initialize_repository(tmp_path)

    commit = create_initial_commit(repo, tmp_path)

    report = GitDiffAnalyzer().analyze(
        str(tmp_path),
        base_commit=commit.hexsha,
    )

    assert report.has_changes is False
    assert report.total_changed_files == 0
    assert report.diff_text == ""


def test_analyzer_rejects_invalid_repository(tmp_path):
    analyzer = GitDiffAnalyzer()

    try:
        analyzer.analyze(str(tmp_path))
        assert False, "Expected ValueError"
    except ValueError as error:
        assert "Git repository" in str(error)


def test_analyzer_rejects_invalid_base_commit(tmp_path):
    repo = initialize_repository(tmp_path)
    create_initial_commit(repo, tmp_path)

    try:
        GitDiffAnalyzer().analyze(
            str(tmp_path),
            base_commit="invalid-commit",
        )
        assert False, "Expected ValueError"
    except ValueError as error:
        assert "base commit" in str(error)


def test_analyzer_detects_unstaged_changes(tmp_path):
    repo = initialize_repository(tmp_path)
    create_initial_commit(repo, tmp_path)

    file_path = tmp_path / "example.py"
    file_path.write_text("unstaged content", encoding="utf-8")

    report = GitDiffAnalyzer().analyze(str(tmp_path))

    assert "example.py" in report.unstaged_files
    assert "example.py" in report.modified_files
    assert report.unstaged_diff_text
    assert report.has_changes is True


def test_analyzer_detects_staged_changes(tmp_path):
    repo = initialize_repository(tmp_path)
    create_initial_commit(repo, tmp_path)

    file_path = tmp_path / "example.py"
    file_path.write_text("staged content", encoding="utf-8")

    repo.index.add(["example.py"])

    report = GitDiffAnalyzer().analyze(str(tmp_path))

    assert "example.py" in report.staged_files
    assert "example.py" in report.modified_files
    assert report.staged_diff_text
    assert report.has_changes is True


def test_analyzer_detects_untracked_files(tmp_path):
    repo = initialize_repository(tmp_path)
    create_initial_commit(repo, tmp_path)

    new_file = tmp_path / "new_file.py"
    new_file.write_text("new content", encoding="utf-8")

    report = GitDiffAnalyzer().analyze(str(tmp_path))

    assert "new_file.py" in report.untracked_files
    assert "new_file.py" in report.added_files
    assert "new_file.py" in report.changed_files
    assert report.has_changes is True


def test_analyzer_detects_staged_and_unstaged_changes(tmp_path):
    repo = initialize_repository(tmp_path)
    create_initial_commit(repo, tmp_path)

    file_path = tmp_path / "example.py"

    file_path.write_text("staged content", encoding="utf-8")
    repo.index.add(["example.py"])

    file_path.write_text("unstaged content", encoding="utf-8")

    report = GitDiffAnalyzer().analyze(str(tmp_path))

    assert "example.py" in report.staged_files
    assert "example.py" in report.unstaged_files
    assert report.has_changes is True
