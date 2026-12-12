
from pathlib import Path

from agents.repository_agent import RepositoryAnalystAgent
from agents.bug_agent import BugDetectionAgent
from agents.fix_agent import CodeFixAgent
from agents.testing_agent import TestingAgent
from agents.review_agent import ReviewAgent

from approval.approval_manager import ApprovalManager
from patching.patch_applier import PatchApplier

from git_integration.diff_analyzer import GitDiffAnalyzer


class RepoPilotOrchestrator:

    def __init__(
        self,
        repository_agent=None,
        bug_agent=None,
        fix_agent=None,
        testing_agent=None,
        review_agent=None,
        approval_manager=None,
        patch_applier=None,
        git_diff_analyzer=None,
    ):

        self.repository_agent = (
            repository_agent or RepositoryAnalystAgent()
        )

        self.bug_agent = bug_agent or BugDetectionAgent()

        self.fix_agent = fix_agent or CodeFixAgent()

        self.testing_agent = (
            testing_agent or TestingAgent()
        )

        self.review_agent = (
            review_agent or ReviewAgent()
        )

        self.approval_manager = (
            approval_manager or ApprovalManager()
        )

        self.patch_applier = (
            patch_applier or PatchApplier()
        )

        self.git_diff_analyzer = (
            git_diff_analyzer or GitDiffAnalyzer()
        )

    def run(self, repository_path: str) -> dict:

        root = Path(repository_path).resolve()

        if not root.exists():
            raise FileNotFoundError(
                f"Repository path does not exist: {root}"
            )

        if not root.is_dir():
            raise NotADirectoryError(
                f"Repository path is not a directory: {root}"
            )

        repository_report = (
            self.repository_agent.analyze_repository(
                str(root)
            )
        )

        bug_report = self.bug_agent.detect_bugs(
            str(root)
        )

        fix_report = self.fix_agent.prepare_fixes(
            repository_path=str(root),
            changes=bug_report.findings,
        )

        test_report = self.testing_agent.plan_tests(
            repository_path=str(root),
            fix_report=fix_report,
        )

        review_input = test_report.model_dump()

        review_input["status"] = "not_executed"
        review_input["success"] = False

        review_report = self.review_agent.review(
            bug_report=bug_report,
            fix_report=fix_report,
            test_report=review_input,
        )

        # Creates a unique approval run.
        approval_report = self.approval_manager.get_report(
          fix_report,
          new_run=True,
        )

        try:
            git_diff_report = self.git_diff_analyzer.analyze(
                str(root)
            )

        except ValueError:
            git_diff_report = None

        return {
            "repository_report": repository_report,
            "bug_report": bug_report,
            "fix_report": fix_report,
            "test_report": test_report,
            "review_report": review_report,
            "approval_report": approval_report,
            "git_diff_report": git_diff_report,
            "application_report": None,
            "human_approval_required": True,
            "changes_applied": False,
        }

    def record_patch_decision(
        self,
        run_result: dict,
        patch_index: int,
        decision: str,
        reviewer: str = "human",
        comment: str = "",
    ):

        fix_report = run_result["fix_report"]

        current_approval_report = (
            run_result["approval_report"]
        )

        if current_approval_report is None:
            raise ValueError(
                "An approval report is required."
            )

        approval_report = (
            self.approval_manager.submit_decision(
                fix_report=fix_report,
                patch_index=patch_index,
                decision=decision,
                reviewer=reviewer,
                comment=comment,
                run_id=current_approval_report.run_id,
            )
        )

        run_result["approval_report"] = approval_report

        return approval_report

    def apply_approved_changes(self, run_result: dict):

        if run_result.get("approval_report") is None:
            raise ValueError(
                "An approval report is required."
            )

        fix_report = run_result["fix_report"]

        approval_report = run_result["approval_report"]

        application_report = (
            self.patch_applier.apply_approved_patches(
                repository_path=fix_report.repository_path,
                fix_report=fix_report,
                approval_report=approval_report,
            )
        )

        run_result["application_report"] = (
            application_report
        )

        run_result["changes_applied"] = (
            application_report.changes_applied
        )

        try:
            run_result["git_diff_report"] = (
                self.git_diff_analyzer.analyze(
                    fix_report.repository_path
                )
            )

        except ValueError:
            run_result["git_diff_report"] = None

        return application_report

    def get_approval_history(self, repository_path: str):
        """
        Retrieve persistent approval history.
        """

        return self.approval_manager.get_approval_history(
            repository_path
        )
    def rollback_applied_changes(self, run_result: dict):
        """
        Roll back previously applied patches using the
        persistent rollback record.
        """

        application_report = run_result.get(
            "application_report"
        )

        if application_report is None:
            raise ValueError(
                "No patch application report is available."
            )

        if not application_report.changes_applied:
            raise ValueError(
                "There are no applied changes to roll back."
            )

        rollback_id = application_report.rollback_id

        if not rollback_id:
            raise ValueError(
                "No rollback ID is available."
            )

        repository_path = (
            application_report.repository_path
        )

        rollback_report = (
            self.patch_applier.rollback_manager.rollback(
                repository_path=repository_path,
                rollback_id=rollback_id,
            )
        )

        run_result["rollback_report"] = rollback_report

        if rollback_report.rollback_completed:
            run_result["changes_applied"] = False

        try:
            run_result["git_diff_report"] = (
                self.git_diff_analyzer.analyze(
                    repository_path
                )
            )
        except ValueError:
            run_result["git_diff_report"] = None

        return rollback_report