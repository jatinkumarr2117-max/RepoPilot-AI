
from datetime import datetime, timezone

import pytest

from approval.approval_storage import ApprovalStorage
from schemas.approval_report import PatchDecision


@pytest.fixture
def storage(tmp_path):
    database_path = tmp_path / "approvals.db"
    return ApprovalStorage(database_path)


def create_decision(
    run_id="run-001",
    patch_id="patch-001",
    patch_index=0,
    decision="approved",
    reviewer="Abhinav",
    comment="Looks good.",
):
    return PatchDecision(
        run_id=run_id,
        patch_id=patch_id,
        patch_index=patch_index,
        decision=decision,
        reviewer=reviewer,
        comment=comment,
        created_at=datetime.now(timezone.utc),
    )


def test_database_creates_approval_table(storage):

    with storage.get_connection() as connection:
        rows = connection.execute(
            """
            SELECT name
            FROM sqlite_master
            WHERE type = ?
            """,
            ("table",),
        ).fetchall()

    table_names = [row["name"] for row in rows]

    assert "approval_decisions" in table_names


def test_save_approval_decision(storage):

    decision = create_decision()

    storage.save_decision(
        repository_path="C:/test/repository",
        decision=decision,
    )

    results = storage.get_decisions("run-001")

    assert len(results) == 1
    assert results[0]["decision"] == "approved"
    assert results[0]["reviewer"] == "Abhinav"


def test_save_rejected_decision(storage):

    decision = create_decision(
        decision="rejected",
        comment="Needs improvement.",
    )

    storage.save_decision(
        repository_path="C:/test/repository",
        decision=decision,
    )

    results = storage.get_decisions("run-001")

    assert results[0]["decision"] == "rejected"
    assert results[0]["comment"] == "Needs improvement."


def test_decisions_are_isolated_by_run(storage):

    first = create_decision(
        run_id="run-001",
        patch_id="patch-001",
    )

    second = create_decision(
        run_id="run-002",
        patch_id="patch-001",
    )

    storage.save_decision("C:/test/repository", first)
    storage.save_decision("C:/test/repository", second)

    first_results = storage.get_decisions("run-001")
    second_results = storage.get_decisions("run-002")

    assert len(first_results) == 1
    assert len(second_results) == 1

    assert first_results[0]["run_id"] == "run-001"
    assert second_results[0]["run_id"] == "run-002"


def test_repository_approval_history(storage):

    decision = create_decision()

    storage.save_decision(
        repository_path="C:/test/repository",
        decision=decision,
    )

    history = storage.get_history("C:/test/repository")

    assert len(history) == 1
    assert history[0]["patch_id"] == "patch-001"


def test_decision_survives_new_database_connection(storage):

    decision = create_decision()

    storage.save_decision(
        repository_path="C:/test/repository",
        decision=decision,
    )

    # Open a new connection and retrieve the saved decision.
    with storage.get_connection() as connection:

        row = connection.execute(
            """
            SELECT decision, reviewer, comment
            FROM approval_decisions
            WHERE run_id = ?
            """,
            ("run-001",),
        ).fetchone()

    assert row["decision"] == "approved"
    assert row["reviewer"] == "Abhinav"
    assert row["comment"] == "Looks good."


def test_storage_rejects_empty_run_id(storage):

    decision = create_decision(run_id="")

    with pytest.raises(ValueError, match="Run ID"):
        storage.save_decision(
            repository_path="C:/test/repository",
            decision=decision,
        )
