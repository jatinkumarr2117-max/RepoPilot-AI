
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.audit_log import AuditLog


def create_audit_log(
    db: Session,
    action: str,
    resource_type: str,
    resource_id: UUID | None = None,
    user_id: UUID | None = None,
    details: str | None = None,
) -> AuditLog:

    audit_log = AuditLog(
        user_id=user_id,
        action=action,
        resource_type=resource_type,
        resource_id=resource_id,
        details=details,
    )

    db.add(audit_log)
    db.commit()
    db.refresh(audit_log)

    return audit_log


def get_user_audit_logs(
    db: Session,
    user_id: UUID,
) -> list[AuditLog]:

    return list(
        db.scalars(
            select(AuditLog)
            .where(AuditLog.user_id == user_id)
            .order_by(AuditLog.created_at.desc())
        ).all()
    )


def get_audit_log_by_id(
    db: Session,
    log_id: UUID,
    user_id: UUID,
) -> AuditLog | None:

    return db.scalar(
        select(AuditLog).where(
            (AuditLog.id == log_id)
            & (AuditLog.user_id == user_id)
        )
    )
