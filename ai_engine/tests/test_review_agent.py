
from agents.review_agent import ReviewAgent


def test_successful_review_is_ready_for_human_review():
    agent = ReviewAgent()

    report = agent.review(
        bug_report={"unresolved_count": 0},
        fix_report={"status": "completed"},
        test_report={
            "passed": 10,
            "failed": 0,
            "skipped": 0,
            "status": "passed"
        }
    )

    assert report.status == "ready_for_human_review"
    assert report.tests_passed is True


def test_failed_tests_require_changes():
    agent = ReviewAgent()

    report = agent.review(
        bug_report={"unresolved_count": 0},
        fix_report={"status": "completed"},
        test_report={
            "passed": 8,
            "failed": 2,
            "skipped": 0,
            "status": "failed"
        }
    )

    assert report.status == "needs_changes"
    assert report.tests_passed is False
    assert len(report.issues) > 0


def test_missing_test_report_blocks_review():
    agent = ReviewAgent()

    report = agent.review(
        bug_report={"unresolved_count": 0},
        fix_report={"status": "completed"},
        test_report=None
    )

    assert report.status == "blocked"
    assert report.tests_passed is False


def test_human_approval_is_always_required():
    agent = ReviewAgent()

    report = agent.review(
        bug_report={"unresolved_count": 0},
        fix_report={"status": "completed"},
        test_report={
            "passed": 5,
            "failed": 0,
            "status": "passed"
        }
    )

    assert report.human_approval_required is True


def test_missing_fix_report_blocks_review():
    agent = ReviewAgent()

    report = agent.review(
        bug_report={"unresolved_count": 0},
        fix_report=None,
        test_report={
            "passed": 5,
            "failed": 0,
            "status": "passed"
        }
    )

    assert report.status == "blocked"
