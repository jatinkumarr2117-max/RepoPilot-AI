
import logging
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.models.user import User

from app.schemas.project import ProjectCreate, ProjectResponse
from app.schemas.project_dashboard import ProjectDashboardResponse

from app.services.project import (
    create_project,
    get_user_projects,
    get_project_by_id,
    delete_project,
    get_project_dashboard,
)

from app.services.audit_log import create_audit_log


logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/projects",
    tags=["Projects"],
)


def record_project_audit(
    db: Session,
    user_id: UUID,
    project_id: UUID,
    action: str,
    details: str,
) -> None:
    """Record a project event without interrupting the main operation."""

    try:
        create_audit_log(
            db=db,
            action=action,
            resource_type="project",
            resource_id=project_id,
            user_id=user_id,
            details=details,
        )

    except Exception:
        db.rollback()
        logger.exception(
            "Failed to create audit log for project %s",
            project_id,
        )


@router.post(
    "/{repository_id}",
    response_model=ProjectResponse,
    status_code=status.HTTP_201_CREATED,
)
def add_project(
    repository_id: UUID,
    project_data: ProjectCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    try:
        project = create_project(
            db,
            project_data,
            repository_id,
            current_user.id,
        )

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(error),
        ) from error

    record_project_audit(
        db=db,
        user_id=current_user.id,
        project_id=project.id,
        action="project.created",
        details=f"Project '{project.name}' was created.",
    )

    return project


@router.get(
    "/",
    response_model=list[ProjectResponse],
)
def list_projects(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return get_user_projects(
        db,
        current_user.id,
    )


@router.get(
    "/{project_id}/dashboard",
    response_model=ProjectDashboardResponse,
)
def retrieve_project_dashboard(
    project_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    dashboard = get_project_dashboard(
        db,
        project_id,
        current_user.id,
    )

    if not dashboard:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found",
        )

    return dashboard


@router.get(
    "/{project_id}",
    response_model=ProjectResponse,
)
def retrieve_project(
    project_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    project = get_project_by_id(
        db,
        project_id,
        current_user.id,
    )

    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found",
        )

    return project


@router.delete(
    "/{project_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def remove_project(
    project_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    project = get_project_by_id(
        db,
        project_id,
        current_user.id,
    )

    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found",
        )

    project_name = project.name

    delete_project(db, project)

    record_project_audit(
        db=db,
        user_id=current_user.id,
        project_id=project_id,
        action="project.deleted",
        details=f"Project '{project_name}' was deleted.",
    )

    return None
