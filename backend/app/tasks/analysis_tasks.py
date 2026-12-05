from datetime import datetime, timezone
from uuid import UUID

from app.core.celery_app import celery_app
from app.core.database import SessionLocal
from app.models.analysis import Analysis


@celery_app.task(
    name="app.tasks.analysis_tasks.process_analysis"
)
def process_analysis(analysis_id: str):
    """
    Background task for processing repository analysis.

    Updates the analysis record before the AI engine
    is connected to the actual analysis pipeline.

    Handles failures by updating the database status.
    """

    db = SessionLocal()
    analysis_uuid = None

    try:
        # Convert the supplied ID into a UUID.
        analysis_uuid = UUID(analysis_id)

        # Find the analysis record.
        analysis = db.get(Analysis, analysis_uuid)

        # Stop if the analysis does not exist.
        if not analysis:
            return {
                "analysis_id": analysis_id,
                "status": "not_found",
                "message": "Analysis record does not exist",
            }

        # Mark the analysis as processing.
        analysis.status = "processing"
        analysis.started_at = datetime.now(timezone.utc)
        analysis.completed_at = None

        db.commit()

        return {
            "analysis_id": analysis_id,
            "status": "processing",
            "message": (
                "Analysis accepted for AI engine integration"
            ),
        }

    except Exception:
        # Roll back any incomplete database transaction.
        db.rollback()

        # Try to record the failure in PostgreSQL.
        if analysis_uuid is not None:
            try:
                analysis = db.get(
                    Analysis,
                    analysis_uuid,
                )

                if analysis:
                    analysis.status = "failed"
                    analysis.completed_at = datetime.now(
                        timezone.utc
                    )
                    analysis.summary = (
                        "Analysis processing failed. Please retry."
                    )

                    db.commit()

            except Exception:
                db.rollback()

        # Notify Celery that the task failed.
        raise

    finally:
        # Always close the database session.
        db.close()