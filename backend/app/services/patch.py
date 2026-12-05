
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.patch import Patch
from app.models.finding import Finding
from app.models.analysis import Analysis
from app.models.project import Project
from app.models.repository import Repository


def create_patch(
    db: Session,
    finding_id: UUID,
    owner_id: UUID,
    file_path: str,
    original_code: str,
    proposed_code: str,
) -> Patch:

    finding = db.scalar(
        select(Finding)
        .join(Analysis, Finding.analysis_id == Analysis.id)
        .join(Project, Analysis.project_id == Project.id)
        .join(Repository, Project.repository_id == Repository.id)
        .where(
            (Finding.id == finding_id)
            & (Repository.owner_id == owner_id)
        )
    )

    if not finding:
        raise ValueError("Finding not found")

    new_patch = Patch(
        finding_id=finding_id,
        file_path=file_path,
        original_code=original_code,
        proposed_code=proposed_code,
        status="pending",
    )

    db.add(new_patch)
    db.commit()
    db.refresh(new_patch)

    return new_patch


def get_finding_patches(
    db: Session,
    finding_id: UUID,
    owner_id: UUID,
) -> list[Patch]:

    return list(
        db.scalars(
            select(Patch)
            .join(Finding, Patch.finding_id == Finding.id)
            .join(Analysis, Finding.analysis_id == Analysis.id)
            .join(Project, Analysis.project_id == Project.id)
            .join(Repository, Project.repository_id == Repository.id)
            .where(
                (Finding.id == finding_id)
                & (Repository.owner_id == owner_id)
            )
            .order_by(Patch.created_at.desc())
        ).all()
    )


def get_patch_by_id(
    db: Session,
    patch_id: UUID,
    owner_id: UUID,
) -> Patch | None:

    return db.scalar(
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


def update_patch_status(
    db: Session,
    patch: Patch,
    new_status: str,
) -> Patch:

    allowed_statuses = {
        "approved",
        "rejected",
    }

    if new_status not in allowed_statuses:
        raise ValueError("Invalid patch status")

    if patch.status != "pending":
        raise ValueError("Only pending patches can be reviewed")

    patch.status = new_status

    db.commit()
    db.refresh(patch)

    return patch
