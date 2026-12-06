
import logging
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.models.user import User
from app.schemas.finding import FindingCreate, FindingResponse

from app.services.finding import (
    create_finding,
    get_analysis_findings,
    get_finding_by_id,
)

from app.services.audit_log import create_audit_log


logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/findings",
    tags=["Findings"],
)


@router.post(
    "/analysis/{analysis_id}",
    response_model=FindingResponse,
    status_code=status.HTTP_201_CREATED,
)
def add_finding(
    analysis_id: UUID,
    finding_data: FindingCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    try:
        finding = create_finding(
            db=db,
            analysis_id=analysis_id,
            owner_id=current_user.id,
            title=finding_data.title,
            description=finding_data.description,
            severity=finding_data.severity,
            category=finding_data.category,
            file_path=finding_data.file_path,
            line_number=finding_data.line_number,
        )

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(error),
        ) from error

    try:
        create_audit_log(
            db=db,
            action="finding.created",
            resource_type="finding",
            resource_id=finding.id,
            user_id=current_user.id,
            details=(
                f"Finding created with severity "
                f"'{finding.severity}' and category "
                f"'{finding.category}'."
            ),
        )

    except Exception:
        db.rollback()
        logger.exception(
            "Failed to create audit log for finding %s",
            finding.id,
        )

    return finding


@router.get(
    "/analysis/{analysis_id}",
    response_model=list[FindingResponse],
)
def list_findings(
    analysis_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    try:
        return get_analysis_findings(
            db,
            analysis_id,
            current_user.id,
        )

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(error),
        ) from error


@router.get(
    "/{finding_id}",
    response_model=FindingResponse,
)
def retrieve_finding(
    finding_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    finding = get_finding_by_id(
        db,
        finding_id,
        current_user.id,
    )

    if not finding:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Finding not found",
        )

    return finding
