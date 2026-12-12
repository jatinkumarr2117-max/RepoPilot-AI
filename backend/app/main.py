
from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import get_db

from app.routes.auth import router as auth_router
from app.routes.repositories import router as repositories_router
from app.routes.project import router as projects_router
from app.routes.analyses import router as analyses_router
from app.routes.finding import router as findings_router
from app.routes.patches import router as patches_router
from app.routes.test_run import router as test_runs_router
from app.routes.audit_logs import router as audit_logs_router
from app.routes.github import router as github_router


app = FastAPI(
    title=settings.APP_NAME,
    description="AI-powered software engineering assistant",
    version=settings.APP_VERSION,
    debug=settings.DEBUG,
)


# CORS configuration for frontend communication
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Register API routers
app.include_router(auth_router)
app.include_router(repositories_router)
app.include_router(projects_router)
app.include_router(analyses_router)
app.include_router(findings_router)
app.include_router(patches_router)
app.include_router(test_runs_router)
app.include_router(audit_logs_router)
app.include_router(github_router)


# Root endpoint
@app.get("/")
def root():
    return {
        "message": "Welcome to RepoPilot AI",
        "status": "running",
        "version": settings.APP_VERSION,
    }


# General health endpoint
@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": settings.APP_NAME,
    }


# Database health endpoint
@app.get("/health/database")
def database_health_check(
    db: Session = Depends(get_db),
):
    try:
        db.execute(text("SELECT 1"))

        return {
            "status": "healthy",
            "database": "connected",
            "service": settings.APP_NAME,
        }

    except Exception:
        return {
            "status": "unhealthy",
            "database": "disconnected",
            "service": settings.APP_NAME,
        }
