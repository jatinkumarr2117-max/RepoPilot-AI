
from git import Repo

from patching.rollback_manager import RollbackManager


def create_git_repository(path):
    path.mkdir(parents=True)

    repo = Repo.init(path)

    repo.config_writer().set_value(
        "user", "name", "RepoPilot Test"
    ).release()

    repo.config_writer().set_value(
        "user", "email", "test@example.com"
    ).release()

    source = path / "example.py"
    source.write_text("print('original')", encoding="utf-8")

    notes = path / "notes.txt"
    notes.write_text("original notes", encoding="utf-8")

    repo.index.add(["example.py", "notes.txt"])
    repo.index.commit("Initial commit")

    return repo, source, notes


def create_rollback(manager, repository, source):
    original_content = "print('original')"
    updated_content = "print('updated')"

    source.write_text(updated_content, encoding="utf-8")

    rollback_id = manager.create_rollback_record(
        str(repository),
        {source: original_content},
        {source: updated_content},
    )

    return rollback_id


def test_git_rollback_allows_expected_unstaged_patch(tmp_path):

    repository = tmp_path / "repository"

    create_git_repository(repository)

    source = repository / "example.py"

    manager = RollbackManager(tmp_path / "backups")

    rollback_id = create_rollback(
        manager,
        repository,
        source,
    )

    report = manager.rollback(
        str(repository),
        rollback_id,
    )

    assert report.status == "rolled_back"
    assert report.rollback_completed is True

    assert source.read_text(encoding="utf-8") == "print('original')"


def test_git_rollback_blocks_staged_target_file(tmp_path):

    repo_path = tmp_path / "repository"

    repo, source, notes = create_git_repository(repo_path)

    manager = RollbackManager(tmp_path / "backups")

    rollback_id = create_rollback(
        manager,
        repo_path,
        source,
    )

    # The target file has now been staged.
    repo.index.add(["example.py"])

    report = manager.rollback(
        str(repo_path),
        rollback_id,
    )

    assert report.status == "blocked"
    assert report.rollback_completed is False

    assert source.read_text(encoding="utf-8") == "print('updated')"


def test_git_rollback_allows_unrelated_staged_changes(tmp_path):

    repo_path = tmp_path / "repository"

    repo, source, notes = create_git_repository(repo_path)

    manager = RollbackManager(tmp_path / "backups")

    rollback_id = create_rollback(
        manager,
        repo_path,
        source,
    )

    # Stage an unrelated file.
    notes.write_text("user's new notes", encoding="utf-8")
    repo.index.add(["notes.txt"])

    report = manager.rollback(
        str(repo_path),
        rollback_id,
    )

    assert report.status == "rolled_back"
    assert report.rollback_completed is True

    assert source.read_text(encoding="utf-8") == "print('original')"

    # Unrelated user work must remain untouched.
    assert notes.read_text(encoding="utf-8") == "user's new notes"


def test_git_rollback_blocks_deleted_target_file(tmp_path):

    repo_path = tmp_path / "repository"

    repo, source, notes = create_git_repository(repo_path)

    manager = RollbackManager(tmp_path / "backups")

    rollback_id = create_rollback(
        manager,
        repo_path,
        source,
    )

    source.unlink()

    repo.index.remove(
        ["example.py"],
        working_tree=False,
    )

    report = manager.rollback(
        str(repo_path),
        rollback_id,
    )

    assert report.status == "blocked"
    assert report.rollback_completed is False

    # Rollback must not recreate a file deleted by the user.
    assert not source.exists()
