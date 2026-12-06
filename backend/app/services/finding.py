
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.finding import Finding
from app.models.analysis import Analysis
from app.models.project import Project
from app.models.repository import Repository


def get_owned_analysis(
    db: Session,
    analysis_id: UUID,
    owner_id: UUID,
) -> Analysis | None:

    return db.scalar(
        select(Analysis)
        .join(Project, Analysis.project_id == Project.id)
        .join(Repository, Project.repository_id == Repository.id)
        .where(
            (Analysis.id == analysis_id)
            & (Repository.owner_id == owner_id)
        )
    )


def create_finding(
    db: Session,
    analysis_id: UUID,
    owner_id: UUID,
    title: str,
    description: str,
    severity: str,
    category: str,
    file_path: str | None = None,
    line_number: int | None = None,
) -> Finding:

    analysis = get_owned_analysis(
        db,
        analysis_id,
        owner_id,
    )

    if not analysis:
        raise ValueError("Analysis not found")

    new_finding = Finding(
        analysis_id=analysis_id,
        title=title,
        description=description,
        severity=severity,
        category=category,
        file_path=file_path,
        line_number=line_number,
    )

    db.add(new_finding)
    db.commit()
    db.refresh(new_finding)

    return new_finding


def get_analysis_findings(
    db: Session,
    analysis_id: UUID,
    owner_id: UUID,
) -> list[Finding]:

    analysis = get_owned_analysis(
        db,
        analysis_id,
        owner_id,
    )

    if not analysis:
        raise ValueError("Analysis not found")

    return list(
        db.scalars(
            select(Finding)
            .where(Finding.analysis_id == analysis_id)
            .order_by(Finding.created_at.desc())
        ).all()
    )


def get_finding_by_id(
    db: Session,
    finding_id: UUID,
    owner_id: UUID,
) -> Finding | None:

    return db.scalar(
        select(Finding)
        .join(Analysis, Finding.analysis_id == Analysis.id)
        .join(Project, Analysis.project_id == Project.id)
        .join(Repository, Project.repository_id == Repository.id)
        .where(
            (Finding.id == finding_id)
            & (Repository.owner_id == owner_id)
        )
    )
