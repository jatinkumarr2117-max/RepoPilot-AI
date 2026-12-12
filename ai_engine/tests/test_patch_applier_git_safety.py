
from git import Repo
from types import SimpleNamespace

from approval.approval_manager import ApprovalManager
from patching.patch_applier import PatchApplier


def create_repository(path):
    repo = Repo.init(path)

    repo.config_writer().set_value(
        "user", "name", "RepoPilot Test"
    ).release()

    repo.config_writer().set_value(
        "user", "email", "test@example.com"
    ).release()

    source = path / "example.py"
    source.write_text("print('old')", encoding="utf-8")

    repo.index.add(["example.py"])
    repo.index.commit("Initial commit")

    return repo


def create_reports(path):
    patch = SimpleNamespace(
        file_path="example.py",
        original_code="print('old')",
        proposed_code="print('new')",
    )

    fix_report = SimpleNamespace(
        repository_path=str(path),
        patches=[patch],
    )

    manager = ApprovalManager()

    manager.submit_decision(
        fix_report,
        0,
        "approved",
    )

    approval_report = manager.get_report(fix_report)

    return fix_report, approval_report


def test_clean_repository_allows_approved_patch(tmp_path):
    create_repository(tmp_path)

    fix_report, approval_report = create_reports(tmp_path)

    report = PatchApplier().apply_approved_patches(
        str(tmp_path),
        fix_report,
        approval_report,
    )

    source = tmp_path / "example.py"

    assert source.read_text(encoding="utf-8") == "print('new')"
    assert report.status == "applied"
    assert report.safety_check_passed is True


def test_user_modified_file_blocks_patch(tmp_path):
    create_repository(tmp_path)

    source = tmp_path / "example.py"
    source.write_text("print('user change')", encoding="utf-8")

    fix_report, approval_report = create_reports(tmp_path)

    report = PatchApplier().apply_approved_patches(
        str(tmp_path),
        fix_report,
        approval_report,
    )

    assert source.read_text(encoding="utf-8") == "print('user change')"
    assert report.status == "blocked"
    assert report.changes_applied is False


def test_unrelated_user_changes_do_not_block_patch(tmp_path):
    create_repository(tmp_path)

    unrelated = tmp_path / "notes.txt"
    unrelated.write_text("My existing notes", encoding="utf-8")

    fix_report, approval_report = create_reports(tmp_path)

    report = PatchApplier().apply_approved_patches(
        str(tmp_path),
        fix_report,
        approval_report,
    )

    source = tmp_path / "example.py"

    assert report.status == "applied"
    assert source.read_text(encoding="utf-8") == "print('new')"
    assert unrelated.read_text(encoding="utf-8") == "My existing notes"


def test_staged_user_changes_block_patch(tmp_path):
    repo = create_repository(tmp_path)

    source = tmp_path / "example.py"
    source.write_text("print('staged change')", encoding="utf-8")

    repo.index.add(["example.py"])

    fix_report, approval_report = create_reports(tmp_path)

    report = PatchApplier().apply_approved_patches(
        str(tmp_path),
        fix_report,
        approval_report,
    )

    assert report.status == "blocked"
    assert source.read_text(encoding="utf-8") == "print('staged change')"
    assert report.changes_applied is False
