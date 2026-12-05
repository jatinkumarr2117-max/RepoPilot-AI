
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.models.user import User
from app.schemas.patch import PatchResponse
from app.services.patch import (
    get_finding_patches,
    get_patch_by_id,
    update_patch_status,
)


router = APIRouter(
    prefix="/patches",
    tags=["Patches"],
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
        return update_patch_status(
            db,
            patch,
            decision,
        )

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(error),
        )
