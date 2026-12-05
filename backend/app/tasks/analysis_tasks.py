
from app.core.celery_app import celery_app


@celery_app.task(
    name="app.tasks.analysis_tasks.process_analysis"
)
def process_analysis(analysis_id: str):
    """
    Background task for processing repository analysis.

    The actual AI analysis pipeline will be connected later.
    """

    print(
        f"Starting background analysis for: {analysis_id}"
    )

    return {
        "analysis_id": analysis_id,
        "status": "processing",
        "message": "Analysis task started successfully",
    }
