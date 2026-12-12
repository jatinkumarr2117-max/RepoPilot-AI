
from datetime import datetime, timezone
from uuid import UUID

from app.core.celery_app import celery_app
from app.core.database import SessionLocal
from app.models.analysis import Analysis
from app.schemas.analysis_result import AnalysisResultCreate
from app.services.analysis_results import save_analysis_result


@celery_app.task(
    name="app.tasks.analysis_tasks.process_analysis"
)
def process_analysis(analysis_id: str):

    db = SessionLocal()
    analysis_uuid = None

    try:
        # Convert the supplied ID into a UUID.
        analysis_uuid = UUID(analysis_id)

        # Find the analysis record.
        analysis = db.get(Analysis, analysis_uuid)

        if analysis is None:
            return {
                "analysis_id": analysis_id,
                "status": "not_found",
                "message": "Analysis record does not exist",
            }

        # Prevent duplicate processing.
        if analysis.status != "queued":
            return {
                "analysis_id": analysis_id,
                "status": analysis.status,
                "message": "Analysis is not queued",
            }

        # Mark the analysis as processing.
        analysis.status = "processing"
        analysis.started_at = datetime.now(timezone.utc)
        analysis.completed_at = None

        db.commit()

        # AI/ML integration will be connected here later.
        # The task waits for actual results from the AI/ML component.
        return {
            "analysis_id": analysis_id,
            "status": "processing",
            "message": "Analysis started and awaiting AI/ML results",
        }

    except Exception:
        db.rollback()

        # Mark the analysis as failed if processing encounters an error.
        if analysis_uuid is not None:
            try:
                analysis = db.get(Analysis, analysis_uuid)

                if analysis and analysis.status in ("queued", "processing"):
                    analysis.status = "failed"
                    analysis.completed_at = datetime.now(timezone.utc)
                    analysis.summary = (
                        "Analysis processing failed. Please retry."
                    )

                    db.commit()

            except Exception:
                db.rollback()

        raise

    finally:
        db.close()


def complete_analysis(
    analysis_id: str,
    result: AnalysisResultCreate,
):
    db = SessionLocal()

    try:
        return save_analysis_result(
            db=db,
            analysis_id=UUID(analysis_id),
            result=result,
        )

    finally:
        db.close()