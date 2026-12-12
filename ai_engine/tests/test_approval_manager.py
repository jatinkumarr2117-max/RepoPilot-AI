
from types import SimpleNamespace

import pytest

from approval.approval_manager import ApprovalManager


@pytest.fixture
def fix_report():
    patches = [
        SimpleNamespace(
            file_path="main.py",
            finding_title="Example bug",
            reason="Fix incorrect condition",
            original_code="if x = 5:",
            proposed_code="if x == 5:",
            diff="- if x = 5:\n+ if x == 5:",
        ),
        SimpleNamespace(
            file_path="utils.py",
            finding_title="Example issue",
            reason="Improve condition",
            original_code="if value:",
            proposed_code="if value is not None:",
            diff="- if value:\n+ if value is not None:",
        ),
    ]

    return SimpleNamespace(
        repository_path="sample_repository",
        patches=patches,
    )


def test_initial_approval_status_is_pending(fix_report):
    manager = ApprovalManager()

    report = manager.get_report(fix_report)

    assert report.status == "pending"
    assert report.total_patches == 2
    assert report.pending_count == 2


def test_human_can_approve_patch(fix_report):
    manager = ApprovalManager()

    report = manager.submit_decision(
        fix_report,
        patch_index=0,
        decision="approved",
    )

    assert report.approved_count == 1
    assert report.pending_count == 1
    assert report.status == "partially_reviewed"


def test_human_can_reject_patch(fix_report):
    manager = ApprovalManager()

    report = manager.submit_decision(
        fix_report,
        patch_index=0,
        decision="rejected",
    )

    assert report.rejected_count == 1
    assert report.pending_count == 1


def test_invalid_patch_index_is_rejected(fix_report):
    manager = ApprovalManager()

    with pytest.raises(IndexError):
        manager.submit_decision(
            fix_report,
            patch_index=5,
            decision="approved",
        )


def test_approval_never_applies_changes(fix_report):
    manager = ApprovalManager()

    report = manager.submit_decision(
        fix_report,
        patch_index=0,
        decision="approved",
    )

    assert report.human_approval_required is True
    assert report.changes_applied is False
