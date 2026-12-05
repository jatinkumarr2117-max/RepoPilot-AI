from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.models.user import User

from app.schemas.analyses import AnalysisResponse

from app.services.analyses import (
    create_analysis,
    get_user_analyses,
    get_analysis_by_id,
)


router = APIRouter(
    prefix="/analyses",
    tags=["Analyses"],
)


@router.post(
    "/{project_id}",
    response_model=AnalysisResponse,
    status_code=status.HTTP_201_CREATED,
)
def start_analysis(
    project_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    try:
        return create_analysis(
            db,
            project_id,
            current_user.id,
        )

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(error),
        )


@router.get(
    "/",
    response_model=list[AnalysisResponse],
)
def list_analyses(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return get_user_analyses(
        db,
        current_user.id,
    )


@router.get(
    "/{analysis_id}",
    response_model=AnalysisResponse,
)
def retrieve_analysis(
    analysis_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    analysis = get_analysis_by_id(
        db,
        analysis_id,
        current_user.id,
    )

    if not analysis:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Analysis not found",
        )

    return analysis