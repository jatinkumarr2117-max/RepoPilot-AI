
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.project import Project
from app.models.repository import Repository
from app.models.analysis import Analysis
from app.models.finding import Finding
from app.models.patch import Patch
from app.schemas.project import ProjectCreate


def create_project(
    db: Session,
    project_data: ProjectCreate,
    repository_id: UUID,
    owner_id: UUID,
) -> Project:

    repository = db.scalar(
        select(Repository).where(
            (Repository.id == repository_id)
            & (Repository.owner_id == owner_id)
        )
    )

    if not repository:
        raise ValueError("Repository not found")

    new_project = Project(
        repository_id=repository_id,
        name=project_data.name,
        description=project_data.description,
        status="created",
    )

    db.add(new_project)
    db.commit()
    db.refresh(new_project)

    return new_project


def get_user_projects(
    db: Session,
    owner_id: UUID,
) -> list[Project]:

    return list(
        db.scalars(
            select(Project)
            .join(Repository, Project.repository_id == Repository.id)
            .where(Repository.owner_id == owner_id)
            .order_by(Project.created_at.desc())
        ).all()
    )


def get_project_by_id(
    db: Session,
    project_id: UUID,
    owner_id: UUID,
) -> Project | None:

    return db.scalar(
        select(Project)
        .join(Repository, Project.repository_id == Repository.id)
        .where(
            (Project.id == project_id)
            & (Repository.owner_id == owner_id)
        )
    )


def delete_project(
    db: Session,
    project: Project,
) -> None:

    db.delete(project)
    db.commit()


def get_project_dashboard(
    db: Session,
    project_id: UUID,
    owner_id: UUID,
) -> dict | None:

    project = get_project_by_id(
        db,
        project_id,
        owner_id,
    )

    if not project:
        return None

    total_analyses = db.scalar(
        select(func.count(Analysis.id))
        .where(Analysis.project_id == project_id)
    ) or 0

    completed_analyses = db.scalar(
        select(func.count(Analysis.id))
        .where(
            (Analysis.project_id == project_id)
            & (Analysis.status == "completed")
        )
    ) or 0

    failed_analyses = db.scalar(
        select(func.count(Analysis.id))
        .where(
            (Analysis.project_id == project_id)
            & (Analysis.status == "failed")
        )
    ) or 0

    total_findings = db.scalar(
        select(func.count(Finding.id))
        .join(Analysis, Finding.analysis_id == Analysis.id)
        .where(Analysis.project_id == project_id)
    ) or 0

    total_patches = db.scalar(
        select(func.count(Patch.id))
        .join(Finding, Patch.finding_id == Finding.id)
        .join(Analysis, Finding.analysis_id == Analysis.id)
        .where(Analysis.project_id == project_id)
    ) or 0

    recent_analyses = list(
        db.scalars(
            select(Analysis)
            .where(Analysis.project_id == project_id)
            .order_by(Analysis.created_at.desc())
            .limit(5)
        ).all()
    )

    return {
        "project_id": project.id,
        "name": project.name,
        "description": project.description,
        "status": project.status,
        "created_at": project.created_at,
        "total_analyses": total_analyses,
        "completed_analyses": completed_analyses,
        "failed_analyses": failed_analyses,
        "total_findings": total_findings,
        "total_patches": total_patches,
        "recent_analyses": recent_analyses,
    }
