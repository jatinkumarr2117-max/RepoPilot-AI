
import pytest

from git import Repo

from git_integration.safety_guard import GitSafetyGuard


def create_repository(path):

    repo = Repo.init(path)

    repo.config_writer().set_value(
        "user", "name", "RepoPilot Test"
    ).release()

    repo.config_writer().set_value(
        "user", "email", "test@example.com"
    ).release()

    source = path / "example.py"
    source.write_text("print('original')", encoding="utf-8")

    repo.index.add(["example.py"])
    repo.index.commit("Initial commit")

    return repo


def test_clean_target_file_is_safe(tmp_path):

    create_repository(tmp_path)

    report = GitSafetyGuard().check_repository(
        str(tmp_path),
        ["example.py"],
    )

    assert report.status == "safe"
    assert report.can_apply_patches is True
    assert report.conflicting_files == []


def test_modified_target_file_is_blocked(tmp_path):

    create_repository(tmp_path)

    source = tmp_path / "example.py"
    source.write_text("print('user change')", encoding="utf-8")

    report = GitSafetyGuard().check_repository(
        str(tmp_path),
        ["example.py"],
    )

    assert report.status == "blocked"
    assert report.can_apply_patches is False
    assert "example.py" in report.conflicting_files


def test_untracked_target_file_is_blocked(tmp_path):

    create_repository(tmp_path)

    source = tmp_path / "new.py"
    source.write_text("print('new')", encoding="utf-8")

    report = GitSafetyGuard().check_repository(
        str(tmp_path),
        ["new.py"],
    )

    assert report.status == "blocked"
    assert "new.py" in report.conflicting_files


def test_staged_target_file_is_blocked(tmp_path):

    repo = create_repository(tmp_path)

    source = tmp_path / "example.py"
    source.write_text("print('staged')", encoding="utf-8")

    repo.index.add(["example.py"])

    report = GitSafetyGuard().check_repository(
        str(tmp_path),
        ["example.py"],
    )

    assert report.status == "blocked"


def test_unrelated_modified_file_does_not_block_target(tmp_path):

    create_repository(tmp_path)

    unrelated = tmp_path / "other.py"
    unrelated.write_text("print('user work')", encoding="utf-8")

    report = GitSafetyGuard().check_repository(
        str(tmp_path),
        ["example.py"],
    )

    assert report.status == "safe"
    assert report.can_apply_patches is True


def test_path_traversal_is_blocked(tmp_path):

    create_repository(tmp_path)

    report = GitSafetyGuard().check_repository(
        str(tmp_path),
        ["../outside.py"],
    )

    assert report.status == "blocked"
    assert report.can_apply_patches is False


def test_absolute_path_is_blocked(tmp_path):

    create_repository(tmp_path)

    report = GitSafetyGuard().check_repository(
        str(tmp_path),
        [str(tmp_path / "example.py")],
    )

    assert report.status == "blocked"


def test_human_confirmation_is_always_required(tmp_path):

    create_repository(tmp_path)

    report = GitSafetyGuard().check_repository(
        str(tmp_path),
        ["example.py"],
    )

    assert report.human_confirmation_required is True


def test_missing_repository_is_rejected(tmp_path):

    missing = tmp_path / "missing"

    with pytest.raises(FileNotFoundError):
        GitSafetyGuard().check_repository(
            str(missing),
            ["example.py"],
        )
