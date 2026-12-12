
from datetime import datetime, timezone
from uuid import UUID
import logging

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.models.user import User

from app.schemas.analyses import AnalysisResponse
from app.schemas.analyses import AnalysisSummaryResponse

from app.services.analyses import (
    create_analysis,
    get_user_analyses,
    get_analysis_by_id,
    get_analysis_summary,
)

from app.services.audit_log import create_audit_log
from app.tasks.analysis_tasks import process_analysis


logger = logging.getLogger(__name__)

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
        analysis = create_analysis(
            db,
            project_id,
            current_user.id,
        )

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(error),
        ) from error

    try:
        process_analysis.delay(str(analysis.id))

    except Exception as error:
        logger.exception(
            "Failed to submit analysis %s to Celery",
            analysis.id,
        )

        try:
            analysis.status = "failed"
            analysis.completed_at = datetime.now(timezone.utc)
            analysis.summary = (
                "Analysis could not be queued. Please retry."
            )

            db.commit()

        except Exception:
            db.rollback()
            logger.exception(
                "Failed to record queue submission failure"
            )

        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Analysis service is temporarily unavailable. Please retry.",
        ) from error

    try:
        create_audit_log(
            db=db,
            action="analysis.started",
            resource_type="analysis",
            resource_id=analysis.id,
            user_id=current_user.id,
            details="Analysis successfully submitted to the background queue.",
        )

    except Exception:
        db.rollback()
        logger.exception(
            "Failed to create audit log for analysis %s",
            analysis.id,
        )

    return analysis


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
    "/{analysis_id}/summary",
    response_model=AnalysisSummaryResponse,
)
def retrieve_analysis_summary(
    analysis_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    summary = get_analysis_summary(
        db,
        analysis_id,
        current_user.id,
    )

    if not summary:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Analysis not found",
        )

    return summary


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
