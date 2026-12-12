
from datetime import datetime, timezone
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.analysis import Analysis
from app.models.finding import Finding
from app.schemas.analysis_result import AnalysisResultCreate


def save_analysis_result(
    db: Session,
    analysis_id: UUID,
    result: AnalysisResultCreate,
) -> Analysis:

    try:
        # Lock the analysis record to prevent concurrent updates.
        analysis = db.scalar(
            select(Analysis)
            .where(Analysis.id == analysis_id)
            .with_for_update()
        )

        if analysis is None:
            raise ValueError("Analysis not found")

        if analysis.status != "processing":
            raise ValueError(
                "Analysis must be processing before results can be saved"
            )

        # Save all findings received from the AI/ML component.
        for item in result.findings:
            finding = Finding(
                analysis_id=analysis.id,
                title=item.title,
                description=item.description,
                severity=item.severity,
                category=item.category,
                file_path=item.file_path,
                line_number=item.line_number,
            )

            db.add(finding)

        # Update the analysis record.
        analysis.summary = result.summary
        analysis.status = "completed"
        analysis.completed_at = datetime.now(timezone.utc)

        # Save everything in one transaction.
        db.commit()
        db.refresh(analysis)

        return analysis

    except Exception:
        db.rollback()
        raise
