import logging
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import get_current_user

from app.models.user import User

from app.schemas.repository import (
    RepositoryCreate,
    RepositoryResponse,
)

from app.schemas.repository_dashboard import (
    RepositoryDashboardResponse,
)

from app.services.repository import (
    create_repository,
    get_user_repositories,
    get_repository_by_id,
    delete_repository,
    get_repository_dashboard,
)

from app.services.audit_log import create_audit_log


logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/repositories",
    tags=["Repositories"],
)


def record_repository_audit(
    db: Session,
    user_id: UUID,
    repository_id: UUID,
    action: str,
    details: str,
) -> None:
    """Record a repository event without interrupting the main operation."""

    try:
        create_audit_log(
            db=db,
            action=action,
            resource_type="repository",
            resource_id=repository_id,
            user_id=user_id,
            details=details,
        )

    except Exception:
        db.rollback()

        logger.exception(
            "Failed to create audit log for repository %s",
            repository_id,
        )


@router.post(
    "/",
    response_model=RepositoryResponse,
    status_code=status.HTTP_201_CREATED,
)
def add_repository(
    repository_data: RepositoryCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    try:
        repository = create_repository(
            db,
            repository_data,
            current_user.id,
        )

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(error),
        )

    record_repository_audit(
        db=db,
        user_id=current_user.id,
        repository_id=repository.id,
        action="repository.created",
        details=(
            f"Repository '{repository.full_name or repository.name}' "
            "was added."
        ),
    )

    return repository


@router.get(
    "/",
    response_model=list[RepositoryResponse],
)
def list_repositories(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return get_user_repositories(
        db,
        current_user.id,
    )


@router.get(
    "/{repository_id}/dashboard",
    response_model=RepositoryDashboardResponse,
)
def retrieve_repository_dashboard(
    repository_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    repository = get_repository_by_id(
        db,
        repository_id,
        current_user.id,
    )

    if not repository:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Repository not found",
        )

    return get_repository_dashboard(
        db,
        repository,
    )


@router.get(
    "/{repository_id}",
    response_model=RepositoryResponse,
)
def retrieve_repository(
    repository_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    repository = get_repository_by_id(
        db,
        repository_id,
        current_user.id,
    )

    if not repository:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Repository not found",
        )

    return repository


@router.delete(
    "/{repository_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def remove_repository(
    repository_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    repository = get_repository_by_id(
        db,
        repository_id,
        current_user.id,
    )

    if not repository:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Repository not found",
        )

    repository_name = repository.full_name or repository.name

    delete_repository(db, repository)

    record_repository_audit(
        db=db,
        user_id=current_user.id,
        repository_id=repository_id,
        action="repository.deleted",
        details=f"Repository '{repository_name}' was deleted.",
    )

    return None