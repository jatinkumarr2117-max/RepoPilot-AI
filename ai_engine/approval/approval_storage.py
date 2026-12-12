
import sqlite3
from pathlib import Path

from schemas.approval_report import PatchDecision


class ApprovalStorage:
    """
    Persistent SQLite storage for human approval decisions.
    """

    def __init__(self, database_path=None):

        if database_path is None:
            database_path = (
                Path(__file__).resolve().parent.parent
                / "data"
                / "approvals.db"
            )

        self.database_path = Path(database_path)

        self.database_path.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        self.initialize_database()

    def get_connection(self):

        connection = sqlite3.connect(
            str(self.database_path),
            timeout=10,
        )

        connection.row_factory = sqlite3.Row

        return connection

    def initialize_database(self):

        with self.get_connection() as connection:

            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS approval_decisions (

                    id INTEGER PRIMARY KEY AUTOINCREMENT,

                    repository_path TEXT NOT NULL,

                    run_id TEXT NOT NULL,

                    patch_id TEXT NOT NULL,

                    patch_index INTEGER NOT NULL,

                    decision TEXT NOT NULL
                        CHECK(decision IN ('approved', 'rejected')),

                    reviewer TEXT NOT NULL,

                    comment TEXT NOT NULL DEFAULT '',

                    created_at TEXT NOT NULL
                )
                """
            )

            connection.execute(
                """
                CREATE INDEX IF NOT EXISTS
                idx_approval_run_id
                ON approval_decisions(run_id)
                """
            )

            connection.execute(
                """
                CREATE INDEX IF NOT EXISTS
                idx_approval_patch_id
                ON approval_decisions(run_id, patch_id)
                """
            )

            connection.execute(
                """
                CREATE INDEX IF NOT EXISTS
                idx_approval_repository_run
                ON approval_decisions(repository_path, run_id)
                """
            )

    def save_decision(
        self,
        repository_path: str,
        decision: PatchDecision,
    ):

        if not decision.run_id.strip():
            raise ValueError("Run ID cannot be empty.")

        if not decision.patch_id.strip():
            raise ValueError("Patch ID cannot be empty.")

        if not repository_path.strip():
            raise ValueError("Repository path cannot be empty.")

        with self.get_connection() as connection:

            cursor = connection.execute(
                """
                INSERT INTO approval_decisions (
                    repository_path,
                    run_id,
                    patch_id,
                    patch_index,
                    decision,
                    reviewer,
                    comment,
                    created_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    repository_path,
                    decision.run_id,
                    decision.patch_id,
                    decision.patch_index,
                    decision.decision,
                    decision.reviewer,
                    decision.comment,
                    decision.created_at.isoformat(),
                ),
            )

            return cursor.lastrowid

    def get_decisions(
        self,
        run_id: str,
        repository_path: str = None,
    ):
        """
        Retrieve decisions for a run.

        When repository_path is supplied, both repository
        and run ID must match.
        """

        if not run_id or not run_id.strip():
            raise ValueError("Run ID cannot be empty.")

        with self.get_connection() as connection:

            if repository_path is None:

                rows = connection.execute(
                    """
                    SELECT *
                    FROM approval_decisions
                    WHERE run_id = ?
                    ORDER BY id ASC
                    """,
                    (run_id,),
                ).fetchall()

            else:

                if not repository_path.strip():
                    raise ValueError(
                        "Repository path cannot be empty."
                    )

                rows = connection.execute(
                    """
                    SELECT *
                    FROM approval_decisions
                    WHERE run_id = ?
                    AND repository_path = ?
                    ORDER BY id ASC
                    """,
                    (run_id, repository_path),
                ).fetchall()

        return [dict(row) for row in rows]

    def get_history(self, repository_path: str):

        if not repository_path or not repository_path.strip():
            raise ValueError("Repository path cannot be empty.")

        with self.get_connection() as connection:

            rows = connection.execute(
                """
                SELECT *
                FROM approval_decisions
                WHERE repository_path = ?
                ORDER BY id DESC
                """,
                (repository_path,),
            ).fetchall()

        return [dict(row) for row in rows]
