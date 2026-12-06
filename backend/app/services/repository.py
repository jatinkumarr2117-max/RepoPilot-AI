from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.repository import Repository
from app.models.project import Project
from app.models.analysis import Analysis
from app.models.finding import Finding
from app.models.patch import Patch

from app.schemas.repository import RepositoryCreate


def create_repository(
    db: Session,
    repository_data: RepositoryCreate,
    owner_id,
) -> Repository:

    repository_url = str(repository_data.repository_url).rstrip("/")

    existing_repository = db.scalar(
        select(Repository).where(
            (Repository.owner_id == owner_id)
            & (Repository.repository_url == repository_url)
        )
    )

    if existing_repository:
        raise ValueError("This repository is already connected")

    new_repository = Repository(
        owner_id=owner_id,
        name=repository_data.name,
        repository_url=repository_url,
        provider=repository_data.provider,
        default_branch=repository_data.default_branch,
    )

    db.add(new_repository)
    db.commit()
    db.refresh(new_repository)

    return new_repository


def get_user_repositories(
    db: Session,
    owner_id,
) -> list[Repository]:

    return list(
        db.scalars(
            select(Repository)
            .where(Repository.owner_id == owner_id)
            .order_by(Repository.created_at.desc())
        ).all()
    )


def get_repository_by_id(
    db: Session,
    repository_id,
    owner_id,
) -> Repository | None:

    return db.scalar(
        select(Repository).where(
            (Repository.id == repository_id)
            & (Repository.owner_id == owner_id)
        )
    )


def delete_repository(
    db: Session,
    repository: Repository,
) -> None:

    db.delete(repository)
    db.commit()


def get_repository_dashboard(
    db: Session,
    repository: Repository,
) -> dict:

    repository_id = repository.id

    # Total projects belonging to this repository.
    total_projects = db.scalar(
        select(func.count(Project.id)).where(
            Project.repository_id == repository_id
        )
    ) or 0

    # Total analyses across all repository projects.
    total_analyses = db.scalar(
        select(func.count(Analysis.id))
        .join(Project, Analysis.project_id == Project.id)
        .where(Project.repository_id == repository_id)
    ) or 0

    # Completed analyses.
    completed_analyses = db.scalar(
        select(func.count(Analysis.id))
        .join(Project, Analysis.project_id == Project.id)
        .where(
            Project.repository_id == repository_id,
            Analysis.status == "completed",
        )
    ) or 0

    # Failed analyses.
    failed_analyses = db.scalar(
        select(func.count(Analysis.id))
        .join(Project, Analysis.project_id == Project.id)
        .where(
            Project.repository_id == repository_id,
            Analysis.status == "failed",
        )
    ) or 0

    # Total findings across all analyses in this repository.
    total_findings = db.scalar(
        select(func.count(Finding.id))
        .join(Analysis, Finding.analysis_id == Analysis.id)
        .join(Project, Analysis.project_id == Project.id)
        .where(Project.repository_id == repository_id)
    ) or 0

    # Total proposed patches across those findings.
    total_patches = db.scalar(
        select(func.count(Patch.id))
        .join(Finding, Patch.finding_id == Finding.id)
        .join(Analysis, Finding.analysis_id == Analysis.id)
        .join(Project, Analysis.project_id == Project.id)
        .where(Project.repository_id == repository_id)
    ) or 0

    # Five most recently created projects.
    recent_projects = list(
        db.scalars(
            select(Project)
            .where(Project.repository_id == repository_id)
            .order_by(Project.created_at.desc())
            .limit(5)
        ).all()
    )

    return {
        "repository_id": repository.id,
        "repository_name": repository.full_name or repository.name,
        "total_projects": total_projects,
        "total_analyses": total_analyses,
        "completed_analyses": completed_analyses,
        "failed_analyses": failed_analyses,
        "total_findings": total_findings,
        "total_patches": total_patches,
        "recent_projects": recent_projects,
    }