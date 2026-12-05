
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.analysis import Analysis
from app.models.project import Project
from app.models.repository import Repository


def create_analysis(
    db: Session,
    project_id: UUID,
    owner_id: UUID,
) -> Analysis:

    project = db.scalar(
        select(Project)
        .join(
            Repository,
            Project.repository_id == Repository.id,
        )
        .where(
            (Project.id == project_id)
            & (Repository.owner_id == owner_id)
        )
    )

    if not project:
        raise ValueError("Project not found")

    new_analysis = Analysis(
        project_id=project_id,
        status="queued",
        summary=None,
    )

    db.add(new_analysis)
    db.commit()
    db.refresh(new_analysis)

    return new_analysis


def get_user_analyses(
    db: Session,
    owner_id: UUID,
) -> list[Analysis]:

    return list(
        db.scalars(
            select(Analysis)
            .join(Project, Analysis.project_id == Project.id)
            .join(Repository, Project.repository_id == Repository.id)
            .where(Repository.owner_id == owner_id)
            .order_by(Analysis.created_at.desc())
        ).all()
    )


def get_analysis_by_id(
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
