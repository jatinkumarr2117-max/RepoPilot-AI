
import json
import os
from pathlib import Path

import pytest

from patching.rollback_manager import RollbackManager


def create_test_files(tmp_path):
    repository = tmp_path / "repository"
    repository.mkdir()

    file_path = repository / "example.py"

    original_content = "print('original')"
    updated_content = "print('updated')"

    file_path.write_text(updated_content, encoding="utf-8")

    manager = RollbackManager(tmp_path / "backups")

    rollback_id = manager.create_rollback_record(
        str(repository),
        {file_path: original_content},
        {file_path: updated_content},
    )

    return (
        manager,
        repository,
        file_path,
        rollback_id,
        original_content,
        updated_content,
    )


def test_successful_rollback(tmp_path):
    (
        manager,
        repository,
        file_path,
        rollback_id,
        original_content,
        updated_content,
    ) = create_test_files(tmp_path)

    report = manager.rollback(str(repository), rollback_id)

    assert report.status == "rolled_back"
    assert report.rollback_completed is True
    assert file_path.read_text(encoding="utf-8") == original_content


def test_rollback_blocks_modified_file(tmp_path):
    (
        manager,
        repository,
        file_path,
        rollback_id,
        original_content,
        updated_content,
    ) = create_test_files(tmp_path)

    file_path.write_text("user's new changes", encoding="utf-8")

    report = manager.rollback(str(repository), rollback_id)

    assert report.status == "blocked"
    assert report.rollback_completed is False
    assert file_path.read_text(encoding="utf-8") == "user's new changes"


def test_rollback_record_not_found(tmp_path):
    repository = tmp_path / "repository"
    repository.mkdir()

    manager = RollbackManager(tmp_path / "backups")

    report = manager.rollback(
        str(repository),
        "non-existent-rollback-id",
    )

    assert report.status == "not_found"
    assert report.rollback_completed is False


def test_rollback_cannot_be_repeated(tmp_path):
    (
        manager,
        repository,
        file_path,
        rollback_id,
        original_content,
        updated_content,
    ) = create_test_files(tmp_path)

    first_report = manager.rollback(str(repository), rollback_id)

    assert first_report.status == "rolled_back"
    assert file_path.read_text(encoding="utf-8") == original_content

    second_report = manager.rollback(str(repository), rollback_id)

    assert second_report.status == "blocked"
    assert second_report.rollback_completed is False
    assert file_path.read_text(encoding="utf-8") == original_content


def test_failed_multi_file_rollback_recovers_replaced_files(
    tmp_path,
    monkeypatch,
):
    repository = tmp_path / "repository"
    repository.mkdir()

    first = repository / "first.py"
    second = repository / "second.py"

    first_original = "first original"
    second_original = "second original"

    first_updated = "first updated"
    second_updated = "second updated"

    first.write_text(first_updated, encoding="utf-8")
    second.write_text(second_updated, encoding="utf-8")

    manager = RollbackManager(tmp_path / "backups")

    rollback_id = manager.create_rollback_record(
        str(repository),
        {
            first: first_original,
            second: second_original,
        },
        {
            first: first_updated,
            second: second_updated,
        },
    )

    real_replace = os.replace
    failed_once = False

    def failing_replace(source, destination):
        nonlocal failed_once

        if Path(destination) == second and not failed_once:
            failed_once = True
            raise OSError("Simulated replacement failure")

        return real_replace(source, destination)

    monkeypatch.setattr(
        "patching.rollback_manager.os.replace",
        failing_replace,
    )

    report = manager.rollback(str(repository), rollback_id)

    assert report.status == "failed"
    assert report.rollback_completed is False

    # Both files must retain their pre-rollback contents.
    assert first.read_text(encoding="utf-8") == first_updated
    assert second.read_text(encoding="utf-8") == second_updated

    # The failed attempt must not consume the rollback record.
    record_path = (
        tmp_path / "backups" / f"{rollback_id}.json"
    )

    record = json.loads(
        record_path.read_text(encoding="utf-8")
    )

    assert record["status"] == "active"


def test_rollback_rejects_another_repository(tmp_path):
    (
        manager,
        repository,
        file_path,
        rollback_id,
        original_content,
        updated_content,
    ) = create_test_files(tmp_path)

    another_repository = tmp_path / "another_repository"
    another_repository.mkdir()

    report = manager.rollback(
        str(another_repository),
        rollback_id,
    )

    assert report.status == "blocked"
    assert report.rollback_completed is False
    assert file_path.read_text(encoding="utf-8") == updated_content


def test_rollback_record_is_marked_consumed(tmp_path):
    (
        manager,
        repository,
        file_path,
        rollback_id,
        original_content,
        updated_content,
    ) = create_test_files(tmp_path)

    report = manager.rollback(str(repository), rollback_id)

    assert report.status == "rolled_back"

    record_path = (
        tmp_path / "backups" / f"{rollback_id}.json"
    )

    record = json.loads(
        record_path.read_text(encoding="utf-8")
    )

    assert record["status"] == "consumed"
    assert "consumed_at" in record
