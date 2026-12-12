
from typing import Any

from schemas.review_report import ReviewIssue, ReviewReport


class ReviewAgent:
    """
    Reviews bug reports, proposed fixes, and testing results.

    This agent only generates a review report.
    It does not modify or approve repository changes.
    """

    @staticmethod
    def _to_dict(data: Any) -> dict:
        if data is None:
            return {}

        if isinstance(data, dict):
            return data

        if hasattr(data, "model_dump"):
            return data.model_dump()

        if hasattr(data, "__dict__"):
            return vars(data)

        return {}

    @staticmethod
    def _get_value(data: dict, keys: tuple, default=None):
        for key in keys:
            if key in data:
                return data[key]

        return default

    def review(
        self,
        bug_report: Any = None,
        fix_report: Any = None,
        test_report: Any = None
    ) -> ReviewReport:

        issues = []
        recommendations = []

        bug_data = self._to_dict(bug_report)
        fix_data = self._to_dict(fix_report)
        test_data = self._to_dict(test_report)

        # A testing report is required before review can be completed.
        if not test_data:
            issues.append(
                ReviewIssue(
                    category="Testing",
                    severity="high",
                    description="Testing report is missing.",
                    recommendation="Run the Testing Agent and provide its report."
                )
            )

            return ReviewReport(
                status="blocked",
                summary="Review cannot be completed without testing results.",
                issues=issues,
                recommendations=[
                    "Provide a valid testing report before continuing."
                ],
                tests_passed=False,
                human_approval_required=True
            )

        # Read test results.
        failed_tests = self._get_value(
            test_data,
            ("failed", "failures", "tests_failed"),
            0
        )

        test_status = str(
            self._get_value(
                test_data,
                ("status", "result"),
                ""
            )
        ).lower()

        tests_passed = (
            failed_tests == 0
            and test_status not in ("failed", "error", "failure")
            and test_data.get("success", True) is not False
        )

        if not tests_passed:
            issues.append(
                ReviewIssue(
                    category="Testing",
                    severity="high",
                    description="One or more tests failed, or testing reported an unsuccessful result.",
                    recommendation="Investigate the test failures and correct the proposed changes."
                )
            )

            recommendations.append(
                "Do not proceed until the tests pass."
            )

        # Check whether a fix report was supplied.
        if not fix_data:
            issues.append(
                ReviewIssue(
                    category="Code Fix",
                    severity="medium",
                    description="No proposed fix report was provided.",
                    recommendation="Provide the Fix Agent report for review."
                )
            )

        # Check for unresolved bugs when that information is available.
        unresolved = self._get_value(
            bug_data,
            ("unresolved_count", "unresolved_findings"),
            0
        )

        if isinstance(unresolved, list):
            unresolved = len(unresolved)

        if isinstance(unresolved, int) and unresolved > 0:
            issues.append(
                ReviewIssue(
                    category="Bug Detection",
                    severity="medium",
                    description=f"{unresolved} unresolved finding(s) remain.",
                    recommendation="Review the remaining findings before proceeding."
                )
            )

        if not issues:
            recommendations.append(
                "The available reports show no identified blockers."
            )

        # Decide the review status.
        if not test_data or not fix_data:
            status = "blocked"
            summary = "The review is incomplete because required reports are missing."

        elif not tests_passed:
            status = "needs_changes"
            summary = "The proposed changes need further work because testing was unsuccessful."

        else:
            status = "ready_for_human_review"
            summary = "The reports are ready for human review."

        return ReviewReport(
            status=status,
            summary=summary,
            issues=issues,
            recommendations=recommendations,
            tests_passed=tests_passed,
            human_approval_required=True
        )
