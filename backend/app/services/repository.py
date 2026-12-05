
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.repository import Repository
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
