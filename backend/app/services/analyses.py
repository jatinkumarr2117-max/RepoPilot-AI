
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.analysis import Analysis
from app.models.project import Project
from app.models.repository import Repository
from app.models.finding import Finding
from app.models.patch import Patch


def create_analysis(
    db: Session,
    project_id: UUID,
    owner_id: UUID,
) -> Analysis:

    project = db.scalar(
        select(Project)
        .join(
            Repository,
            Project.repository_id == Repository.id,
        )
        .where(
            (Project.id == project_id)
            & (Repository.owner_id == owner_id)
        )
    )

    if not project:
        raise ValueError("Project not found")

    new_analysis = Analysis(
        project_id=project_id,
        status="queued",
        summary=None,
    )

    db.add(new_analysis)
    db.commit()
    db.refresh(new_analysis)

    return new_analysis


def get_user_analyses(
    db: Session,
    owner_id: UUID,
) -> list[Analysis]:

    return list(
        db.scalars(
            select(Analysis)
            .join(Project, Analysis.project_id == Project.id)
            .join(Repository, Project.repository_id == Repository.id)
            .where(Repository.owner_id == owner_id)
            .order_by(Analysis.created_at.desc())
        ).all()
    )


def get_analysis_by_id(
    db: Session,
    analysis_id: UUID,
    owner_id: UUID,
) -> Analysis | None:

    return db.scalar(
        select(Analysis)
        .join(Project, Analysis.project_id == Project.id)
        .join(Repository, Project.repository_id == Repository.id)
        .where(
            (Analysis.id == analysis_id)
            & (Repository.owner_id == owner_id)
        )
    )


def get_analysis_summary(
    db: Session,
    analysis_id: UUID,
    owner_id: UUID,
) -> dict | None:

    analysis = get_analysis_by_id(
        db,
        analysis_id,
        owner_id,
    )

    if not analysis:
        return None

    total_findings = db.scalar(
        select(func.count(Finding.id))
        .where(Finding.analysis_id == analysis_id)
    ) or 0

    severity_counts = db.execute(
        select(
            Finding.severity,
            func.count(Finding.id),
        )
        .where(Finding.analysis_id == analysis_id)
        .group_by(Finding.severity)
    ).all()

    findings_by_severity = {
        severity: count
        for severity, count in severity_counts
    }

    total_patches = db.scalar(
        select(func.count(Patch.id))
        .join(Finding, Patch.finding_id == Finding.id)
        .where(Finding.analysis_id == analysis_id)
    ) or 0

    return {
        "analysis_id": analysis.id,
        "project_id": analysis.project_id,
        "status": analysis.status,
        "summary": analysis.summary,
        "started_at": analysis.started_at,
        "completed_at": analysis.completed_at,
        "created_at": analysis.created_at,
        "total_findings": total_findings,
        "findings_by_severity": findings_by_severity,
        "total_patches": total_patches,
    }
