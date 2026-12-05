
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.project import Project
from app.models.repository import Repository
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
