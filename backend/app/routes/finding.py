
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.models.user import User
from app.schemas.finding import FindingResponse
from app.services.finding import (
    get_analysis_findings,
    get_finding_by_id,
)


router = APIRouter(
    prefix="/findings",
    tags=["Findings"],
)


@router.get(
    "/analysis/{analysis_id}",
    response_model=list[FindingResponse],
)
def list_findings(
    analysis_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    findings = get_analysis_findings(
        db,
        analysis_id,
        current_user.id,
    )

    return findings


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
