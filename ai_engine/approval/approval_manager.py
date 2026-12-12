
import hashlib
import uuid

from datetime import datetime

from approval.approval_storage import ApprovalStorage

from schemas.approval_report import (
    ApprovalReport,
    PatchDecision,
)


class ApprovalManager:

    def __init__(self, storage=None):
        self.storage = storage or ApprovalStorage()
        self._active_runs = {}

    @staticmethod
    def create_patch_id(patch):

        identity = "|".join([
            str(patch.file_path),
            str(getattr(patch, "finding_title", "")),
            str(patch.original_code),
            str(patch.proposed_code),
            str(getattr(patch, "reason", "")),
        ])

        return hashlib.sha256(
            identity.encode("utf-8")
        ).hexdigest()

    def get_patch_preview(self, fix_report, patch_index):

        if (
            not isinstance(patch_index, int)
            or isinstance(patch_index, bool)
            or patch_index < 0
            or patch_index >= len(fix_report.patches)
        ):
            raise IndexError("Invalid patch index.")

        patch = fix_report.patches[patch_index]

        return {
            "patch_index": patch_index,
            "file_path": patch.file_path,
            "finding_title": getattr(
                patch, "finding_title", ""
            ),
            "reason": getattr(patch, "reason", ""),
            "original_code": patch.original_code,
            "proposed_code": patch.proposed_code,
        }

    def get_report(
        self,
        fix_report,
        run_id=None,
        new_run=False,
    ):
        """
        Retrieve the current run's approval report.

        By default, reuse the active run for compatibility
        with existing callers that submit a decision first.

        The orchestrator explicitly requests a new run.
        """

        repository_path = str(fix_report.repository_path)

        if not run_id:

            if new_run:
                run_id = str(uuid.uuid4())

            else:
                run_id = self._active_runs.get(repository_path)

                if not run_id:
                    run_id = str(uuid.uuid4())

        self._active_runs[repository_path] = run_id

        return self.get_approval_report(
            fix_report,
            run_id,
        )

    def submit_decision(
        self,
        fix_report,
        patch_index: int,
        decision: str,
        reviewer: str = "human",
        comment: str = "",
        run_id: str = None,
    ):

        if (
            not isinstance(patch_index, int)
            or isinstance(patch_index, bool)
            or patch_index < 0
            or patch_index >= len(fix_report.patches)
        ):
            raise IndexError("Invalid patch index.")

        if decision not in ("approved", "rejected"):
            raise ValueError(
                "Decision must be approved or rejected."
            )

        if not reviewer or not reviewer.strip():
            raise ValueError("Reviewer cannot be empty.")

        repository_path = str(fix_report.repository_path)

        if not run_id:
            run_id = self._active_runs.get(repository_path)

        if not run_id:
            run_id = str(uuid.uuid4())

        patch = fix_report.patches[patch_index]

        patch_decision = PatchDecision(
            patch_index=patch_index,
            decision=decision,
            reviewer=reviewer,
            comment=comment,
            patch_id=self.create_patch_id(patch),
            run_id=run_id,
        )

        self.storage.save_decision(
            repository_path=repository_path,
            decision=patch_decision,
        )

        self._active_runs[repository_path] = run_id

        return self.get_approval_report(
            fix_report,
            run_id,
        )

    def get_approval_report(self, fix_report, run_id):

        if not run_id:
            raise ValueError("Run ID is required.")

        repository_path = str(fix_report.repository_path)

        rows = self.storage.get_decisions(
            run_id=run_id,
            repository_path=repository_path,
        )

        decisions = []

        for row in rows:

            decisions.append(
                PatchDecision(
                    patch_index=row["patch_index"],
                    decision=row["decision"],
                    reviewer=row["reviewer"],
                    comment=row["comment"],
                    patch_id=row["patch_id"],
                    run_id=row["run_id"],
                    created_at=datetime.fromisoformat(
                        row["created_at"]
                    ),
                )
            )

        latest_decisions = {}

        for item in decisions:
            latest_decisions[item.patch_index] = item

        decisions = list(latest_decisions.values())

        total = len(fix_report.patches)

        approved = sum(
            item.decision == "approved"
            for item in decisions
        )

        rejected = sum(
            item.decision == "rejected"
            for item in decisions
        )

        pending = total - approved - rejected

        if pending == total:
            status = "pending"
        elif pending > 0:
            status = "partially_reviewed"
        else:
            status = "completed"

        return ApprovalReport(
            repository_path=repository_path,
            status=status,
            total_patches=total,
            approved_count=approved,
            rejected_count=rejected,
            pending_count=pending,
            decisions=decisions,
            run_id=run_id,
            human_approval_required=True,
            changes_applied=False,
        )

    def get_approval_history(self, repository_path):

        return self.storage.get_history(
            str(repository_path)
        )
