
import logging
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.models.user import User
from app.schemas.patch import PatchCreate, PatchResponse

from app.services.patch import (
    create_patch,
    get_finding_patches,
    get_patch_by_id,
    update_patch_status,
)

from app.services.audit_log import create_audit_log


logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/patches",
    tags=["Patches"],
)


@router.post(
    "/finding/{finding_id}",
    response_model=PatchResponse,
    status_code=status.HTTP_201_CREATED,
)
def add_patch(
    finding_id: UUID,
    patch_data: PatchCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    try:
        return create_patch(
            db=db,
            finding_id=finding_id,
            owner_id=current_user.id,
            file_path=patch_data.file_path,
            original_code=patch_data.original_code,
            proposed_code=patch_data.proposed_code,
        )

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(error),
        )


@router.get(
    "/finding/{finding_id}",
    response_model=list[PatchResponse],
)
def list_patches(
    finding_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return get_finding_patches(
        db,
        finding_id,
        current_user.id,
    )


@router.get(
    "/{patch_id}",
    response_model=PatchResponse,
)
def retrieve_patch(
    patch_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    patch = get_patch_by_id(
        db,
        patch_id,
        current_user.id,
    )

    if not patch:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Patch not found",
        )

    return patch


@router.patch(
    "/{patch_id}/review",
    response_model=PatchResponse,
)
def review_patch(
    patch_id: UUID,
    decision: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    patch = get_patch_by_id(
        db,
        patch_id,
        current_user.id,
    )

    if not patch:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Patch not found",
        )

    try:
        updated_patch = update_patch_status(
            db,
            patch,
            decision,
        )

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(error),
        )

    # Record the successful patch review.
    try:
        create_audit_log(
            db=db,
            action=f"patch.{decision}",
            resource_type="patch",
            resource_id=updated_patch.id,
            user_id=current_user.id,
            details=f"Patch was successfully {decision}.",
        )

    except Exception:
        db.rollback()
        logger.exception(
            "Failed to create audit log for patch %s",
            updated_patch.id,
        )

    return updated_patch
