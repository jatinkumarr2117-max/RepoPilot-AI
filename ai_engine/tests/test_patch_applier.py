
from git import Repo
from pathlib import Path
from types import SimpleNamespace

from patching.patch_applier import PatchApplier
from schemas.approval_report import PatchDecision

def initialize_git_repository(path):
    repo = Repo.init(path)

    repo.config_writer().set_value(
        "user", "name", "RepoPilot Test"
    ).release()

    repo.config_writer().set_value(
        "user", "email", "test@example.com"
    ).release()

    return repo


def create_reports(repository_path, patches, decisions):
    # Make the test repository clean before patch application.
    repo = Repo(repository_path)

    repo.git.add("-A")

    if not repo.head.is_valid():
        repo.index.commit("Initial test commit")
    elif repo.is_dirty(untracked_files=True):
        repo.index.commit("Initial test commit")

    fix_report = SimpleNamespace(
        repository_path=str(repository_path),
        patches=patches,
    )

    approval_report = SimpleNamespace(
        repository_path=str(repository_path),
        decisions=decisions,
    )

    return fix_report, approval_report

def create_patch(file_path, original_code, proposed_code):
    return SimpleNamespace(
        file_path=file_path,
        original_code=original_code,
        proposed_code=proposed_code,
    )


def test_approved_patch_is_applied(tmp_path):
    initialize_git_repository(tmp_path)
    source = tmp_path / "example.py"
    source.write_text("print('old')", encoding="utf-8")

    patches = [
        create_patch(
            "example.py",
            "print('old')",
            "print('new')",
        )
    ]

    decisions = [
        PatchDecision(patch_index=0, decision="approved")
    ]

    fix_report, approval_report = create_reports(
        tmp_path, patches, decisions
    )

    report = PatchApplier().apply_approved_patches(
        str(tmp_path), fix_report, approval_report
    )

    assert source.read_text(encoding="utf-8") == "print('new')"
    assert report.status == "applied"
    assert report.applied_patches == 1
    assert report.changes_applied is True


def test_rejected_patch_is_not_applied(tmp_path):
    initialize_git_repository(tmp_path)
    source = tmp_path / "example.py"
    source.write_text("print('old')", encoding="utf-8")

    patches = [
        create_patch("example.py", "print('old')", "print('new')")
    ]

    decisions = [
        PatchDecision(patch_index=0, decision="rejected")
    ]

    fix_report, approval_report = create_reports(
        tmp_path, patches, decisions
    )

    report = PatchApplier().apply_approved_patches(
        str(tmp_path), fix_report, approval_report
    )

    assert source.read_text(encoding="utf-8") == "print('old')"
    assert report.status == "no_changes"
    assert report.changes_applied is False


def test_pending_patch_is_not_applied(tmp_path):
    initialize_git_repository(tmp_path)
    source = tmp_path / "example.py"
    source.write_text("print('old')", encoding="utf-8")

    patches = [
        create_patch("example.py", "print('old')", "print('new')")
    ]

    fix_report, approval_report = create_reports(
        tmp_path, patches, []
    )

    report = PatchApplier().apply_approved_patches(
        str(tmp_path), fix_report, approval_report
    )

    assert source.read_text(encoding="utf-8") == "print('old')"
    assert report.skipped_patches == 1
    assert report.changes_applied is False


def test_original_code_must_match_exactly(tmp_path):
    initialize_git_repository(tmp_path)
    source = tmp_path / "example.py"
    source.write_text("print('different')", encoding="utf-8")

    patches = [
        create_patch("example.py", "print('old')", "print('new')")
    ]

    decisions = [
        PatchDecision(patch_index=0, decision="approved")
    ]

    fix_report, approval_report = create_reports(
        tmp_path, patches, decisions
    )

    report = PatchApplier().apply_approved_patches(
        str(tmp_path), fix_report, approval_report
    )

    assert report.status == "failed"
    assert source.read_text(encoding="utf-8") == "print('different')"
    assert report.changes_applied is False


def test_patch_cannot_modify_file_outside_repository(tmp_path):

    repository = tmp_path / "repository"
    repository.mkdir()
    initialize_git_repository(repository)

    outside = tmp_path / "outside.py"
    outside.write_text("print('old')", encoding="utf-8")

    patches = [
        create_patch("../outside.py", "print('old')", "print('new')")
    ]

    decisions = [
        PatchDecision(patch_index=0, decision="approved")
    ]

    fix_report, approval_report = create_reports(
        repository, patches, decisions
    )

    report = PatchApplier().apply_approved_patches(
        str(repository), fix_report, approval_report
    )

    assert report.status == "blocked"
    assert outside.read_text(encoding="utf-8") == "print('old')"


def test_ambiguous_original_code_is_rejected(tmp_path):
    initialize_git_repository(tmp_path)
    source = tmp_path / "example.py"
    source.write_text(
        "print('old')\nprint('old')",
        encoding="utf-8",
    )

    patches = [
        create_patch("example.py", "print('old')", "print('new')")
    ]

    decisions = [
        PatchDecision(patch_index=0, decision="approved")
    ]

    fix_report, approval_report = create_reports(
        tmp_path, patches, decisions
    )

    report = PatchApplier().apply_approved_patches(
        str(tmp_path), fix_report, approval_report
    )

    assert report.status == "failed"
    assert source.read_text(encoding="utf-8") == (
        "print('old')\nprint('old')"
    )


def test_all_approved_patches_are_validated_before_writing(tmp_path):
    initialize_git_repository(tmp_path)
    source = tmp_path / "example.py"
    source.write_text("print('old')", encoding="utf-8")

    patches = [
        create_patch("example.py", "print('old')", "print('new')"),
        create_patch("missing.py", "print('x')", "print('y')"),
    ]

    decisions = [
        PatchDecision(patch_index=0, decision="approved"),
        PatchDecision(patch_index=1, decision="approved"),
    ]

    fix_report, approval_report = create_reports(
        tmp_path, patches, decisions
    )

    report = PatchApplier().apply_approved_patches(
        str(tmp_path), fix_report, approval_report
    )

    assert report.status == "failed"
    assert source.read_text(encoding="utf-8") == "print('old')"
    assert report.changes_applied is False
