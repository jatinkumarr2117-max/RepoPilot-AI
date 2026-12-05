
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.models.user import User
from app.schemas.test_run import TestRunResponse
from app.services.test_run import (
    get_patch_test_runs,
    get_test_run_by_id,
)


router = APIRouter(
    prefix="/test-runs",
    tags=["Test Runs"],
)


@router.get(
    "/patch/{patch_id}",
    response_model=list[TestRunResponse],
)
def list_test_runs(
    patch_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return get_patch_test_runs(
        db,
        patch_id,
        current_user.id,
    )


@router.get(
    "/{test_run_id}",
    response_model=TestRunResponse,
)
def retrieve_test_run(
    test_run_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    test_run = get_test_run_by_id(
        db,
        test_run_id,
        current_user.id,
    )

    if not test_run:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Test run not found",
        )

    return test_run
