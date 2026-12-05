
import logging
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.models.user import User
from app.schemas.test_run import (
    TestRunCreate,
    TestRunResponse,
)
from app.services.audit_log import create_audit_log
from app.services.test_run import (
    create_test_run,
    get_patch_test_runs,
    get_test_run_by_id,
)


logger = logging.getLogger(__name__)


router = APIRouter(
    prefix="/test-runs",
    tags=["Test Runs"],
)


@router.post(
    "/patch/{patch_id}",
    response_model=TestRunResponse,
    status_code=status.HTTP_201_CREATED,
)
def add_test_run(
    patch_id: UUID,
    test_run_data: TestRunCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if (
        test_run_data.passed_tests
        + test_run_data.failed_tests
        > test_run_data.total_tests
    ):
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Passed and failed tests cannot exceed total tests",
        )

    try:
        test_run = create_test_run(
            db=db,
            patch_id=patch_id,
            owner_id=current_user.id,
            status=test_run_data.status,
            total_tests=test_run_data.total_tests,
            passed_tests=test_run_data.passed_tests,
            failed_tests=test_run_data.failed_tests,
            output=test_run_data.output,
        )

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(error),
        )

    try:
        create_audit_log(
            db=db,
            action="test_run.created",
            resource_type="test_run",
            resource_id=test_run.id,
            user_id=current_user.id,
            details=(
                f"Test run created for patch {patch_id}. "
                f"Status: {test_run.status}. "
                f"Total tests: {test_run.total_tests}. "
                f"Passed: {test_run.passed_tests}. "
                f"Failed: {test_run.failed_tests}."
            ),
        )

    except Exception:
        db.rollback()
        logger.exception(
            "Failed to create audit log for test run %s",
            test_run.id,
        )

    return test_run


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
