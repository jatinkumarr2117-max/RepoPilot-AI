
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.test_run import TestRun
from app.models.patch import Patch
from app.models.finding import Finding
from app.models.analysis import Analysis
from app.models.project import Project
from app.models.repository import Repository


def create_test_run(
    db: Session,
    patch_id: UUID,
    owner_id: UUID,
    status: str,
    total_tests: int = 0,
    passed_tests: int = 0,
    failed_tests: int = 0,
    output: str | None = None,
) -> TestRun:

    patch = db.scalar(
        select(Patch)
        .join(Finding, Patch.finding_id == Finding.id)
        .join(Analysis, Finding.analysis_id == Analysis.id)
        .join(Project, Analysis.project_id == Project.id)
        .join(Repository, Project.repository_id == Repository.id)
        .where(
            (Patch.id == patch_id)
            & (Repository.owner_id == owner_id)
        )
    )

    if not patch:
        raise ValueError("Patch not found")

    test_run = TestRun(
        patch_id=patch_id,
        status=status,
        total_tests=total_tests,
        passed_tests=passed_tests,
        failed_tests=failed_tests,
        output=output,
    )

    db.add(test_run)
    db.commit()
    db.refresh(test_run)

    return test_run


def get_patch_test_runs(
    db: Session,
    patch_id: UUID,
    owner_id: UUID,
) -> list[TestRun]:

    return list(
        db.scalars(
            select(TestRun)
            .join(Patch, TestRun.patch_id == Patch.id)
            .join(Finding, Patch.finding_id == Finding.id)
            .join(Analysis, Finding.analysis_id == Analysis.id)
            .join(Project, Analysis.project_id == Project.id)
            .join(Repository, Project.repository_id == Repository.id)
            .where(
                (Patch.id == patch_id)
                & (Repository.owner_id == owner_id)
            )
            .order_by(TestRun.created_at.desc())
        ).all()
    )


def get_test_run_by_id(
    db: Session,
    test_run_id: UUID,
    owner_id: UUID,
) -> TestRun | None:

    return db.scalar(
        select(TestRun)
        .join(Patch, TestRun.patch_id == Patch.id)
        .join(Finding, Patch.finding_id == Finding.id)
        .join(Analysis, Finding.analysis_id == Analysis.id)
        .join(Project, Analysis.project_id == Project.id)
        .join(Repository, Project.repository_id == Repository.id)
        .where(
            (TestRun.id == test_run_id)
            & (Repository.owner_id == owner_id)
        )
    )
