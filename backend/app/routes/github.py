
import logging
import secrets
from datetime import datetime, timezone
from uuid import UUID

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Query,
    status,
)
from fastapi.responses import RedirectResponse
from redis import Redis, RedisError
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import get_db, SessionLocal
from app.core.dependencies import get_current_user

from app.models.user import User

from app.schemas.github_account import GitHubAccountResponse
from app.schemas.github_repository import (
    GitHubRepositoryListResponse,
)

from app.services.github import get_github_client

from app.services.github_oauth import (
    get_github_authorization_url,
    exchange_github_code,
)

from app.services.github_account import (
    save_github_account,
    get_github_account,
    disconnect_github_account,
)

from app.services.github_repository import (
    list_github_repositories,
    MAX_REPOSITORIES_PER_SYNC,
)

from app.services.github_repository_details import (
    get_github_repository_details,
)

from app.services.github_branches import (
    get_github_branches as list_github_branches,
)

from app.services.github_commits import (
    get_github_commits as list_github_commits,
)

from app.services.github_pull_requests import (
    get_github_pull_requests as list_github_pull_requests,
)

from app.services.github_file_contents import (
    get_github_file_contents,
)

from app.services.github_file_tree import (
    get_github_file_tree,
)

from app.services.github_languages import (
    get_github_languages as get_github_repository_languages,
)

from app.services.github_contributors import (
    get_github_contributors as list_github_contributors,
)

from app.services.github_releases import (
    get_github_releases as list_github_releases,
)

from app.services.github_tags import (
    get_github_tags as list_github_tags,
)

from app.services.audit_log import create_audit_log


logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/auth/github",
    tags=["GitHub OAuth"],
)


redis_client = Redis.from_url(
    f"{settings.REDIS_URL}/2",
    decode_responses=True,
)


def record_github_audit(
    user_id: UUID,
    action: str,
    details: str,
    resource_id: UUID | str | None = None,
    resource_type: str = "github_account",
) -> None:
    """
    Record GitHub activity without interrupting the main operation.

    A separate database session is used so audit logging does not
    interfere with the request's existing database transaction.
    """

    db = SessionLocal()

    try:
        create_audit_log(
            db=db,
            action=action,
            resource_type=resource_type,
            resource_id=resource_id,
            user_id=user_id,
            details=details,
        )

    except Exception:
        db.rollback()

        logger.exception(
            "Failed to create GitHub audit log: %s",
            action,
        )

    finally:
        db.close()


def build_repository_full_name(
    owner: str,
    repo: str,
) -> str:
    """Build and validate a GitHub repository full name."""

    if (
        not owner
        or not repo
        or "/" in owner
        or "/" in repo
        or owner in [".", ".."]
        or repo in [".", ".."]
    ):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid GitHub repository owner or name",
        )

    return f"{owner}/{repo}"


# ---------------------------------------------------------
# GITHUB OAUTH LOGIN
# ---------------------------------------------------------

@router.get("/login")
def github_login(
    current_user: User = Depends(get_current_user),
):
    """Start GitHub OAuth authorization."""

    state = secrets.token_urlsafe(32)

    try:
        redis_client.setex(
            f"github_oauth_state:{state}",
            600,
            str(current_user.id),
        )

        authorization_url = get_github_authorization_url(
            state
        )

        return RedirectResponse(
            url=authorization_url,
            status_code=status.HTTP_302_FOUND,
        )

    except RedisError:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="GitHub connection service is unavailable",
        )

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(error),
        )


# ---------------------------------------------------------
# GITHUB OAUTH CALLBACK
# ---------------------------------------------------------

@router.get("/callback")
async def github_callback(
    code: str | None = Query(None),
    state: str | None = Query(None),
    error: str | None = Query(None),
):
    """Complete GitHub OAuth authorization."""

    if not state:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="OAuth state is missing",
        )

    try:
        user_id = redis_client.getdel(
            f"github_oauth_state:{state}"
        )

    except RedisError:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="GitHub connection service is unavailable",
        )

    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid or expired OAuth state",
        )

    if error:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="GitHub authorization was denied or cancelled",
        )

    if not code:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="GitHub authorization code is missing",
        )

    try:
        # Exchange the authorization code for token and scopes.
        oauth_result = await exchange_github_code(code)

        access_token = oauth_result["access_token"]
        granted_scopes = oauth_result.get("scope", "")

        # Retrieve the authenticated GitHub identity.
        github_client = get_github_client(access_token)

        try:
            github_user = github_client.get_user()

            github_user_id = github_user.id
            github_username = github_user.login

        finally:
            github_client.close()

        # Save the GitHub account and granted permissions.
        db = SessionLocal()

        try:
            save_github_account(
                db=db,
                user_id=UUID(user_id),
                github_user_id=github_user_id,
                github_username=github_username,
                access_token=access_token,
                scopes=granted_scopes,
            )

        finally:
            db.close()

        # Record successful GitHub account connection.
        record_github_audit(
            user_id=UUID(user_id),
            action="github.connected",
            resource_id=str(github_user_id),
            details=(
                f"GitHub account '{github_username}' "
                "was connected successfully."
            ),
        )

        return {
            "connected": True,
            "github_username": github_username,
            "granted_scopes": granted_scopes,
            "message": "GitHub account connected successfully",
        }

    except HTTPException:
        raise

    except Exception:
        logger.exception("GitHub OAuth callback failed")

        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="GitHub account connection failed",
        )


# ---------------------------------------------------------
# GITHUB ACCOUNT STATUS
# ---------------------------------------------------------

@router.get(
    "/account",
    response_model=GitHubAccountResponse | None,
)
def github_account_status(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Return the connected GitHub account."""

    return get_github_account(
        db=db,
        user_id=current_user.id,
    )


# ---------------------------------------------------------
# DISCONNECT GITHUB ACCOUNT
# ---------------------------------------------------------

@router.delete("/account")
def github_account_disconnect(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Disconnect the current user's GitHub account."""

    disconnected = disconnect_github_account(
        db=db,
        user_id=current_user.id,
    )

    if not disconnected:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No GitHub account is connected",
        )

    record_github_audit(
        user_id=current_user.id,
        action="github.disconnected",
        details="GitHub account was disconnected.",
    )

    return {
        "disconnected": True,
        "message": "GitHub account disconnected successfully",
    }


# ---------------------------------------------------------
# SYNCHRONIZE GITHUB REPOSITORIES
# ---------------------------------------------------------

@router.get(
    "/repositories",
    response_model=GitHubRepositoryListResponse,
)
def github_repositories(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Retrieve and synchronize repositories from GitHub."""

    try:
        repositories = list_github_repositories(
            db=db,
            user_id=current_user.id,
        )

        record_github_audit(
            user_id=current_user.id,
            action="github.repositories_synced",
            resource_type="github_repository",
            details=(
                f"Successfully synchronized "
                f"{len(repositories)} GitHub repositories."
            ),
        )

        return {
            "total": len(repositories),
            "repositories": repositories,
            "synced_at": datetime.now(timezone.utc),
            "sync_limit": MAX_REPOSITORIES_PER_SYNC,
        }

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(error),
        )


# ---------------------------------------------------------
# REPOSITORY DETAILS
# ---------------------------------------------------------

@router.get(
    "/repositories/{owner}/{repo}/details"
)
def github_repository_details(
    owner: str,
    repo: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Retrieve detailed information about a GitHub repository."""

    repository_full_name = build_repository_full_name(
        owner,
        repo,
    )

    try:
        return get_github_repository_details(
            db=db,
            user_id=current_user.id,
            repository_full_name=repository_full_name,
        )

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(error),
        )


# ---------------------------------------------------------
# REPOSITORY BRANCHES
# ---------------------------------------------------------

@router.get(
    "/repositories/{owner}/{repo}/branches"
)
def github_repository_branches(
    owner: str,
    repo: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Retrieve branches from a GitHub repository."""

    repository_full_name = build_repository_full_name(
        owner,
        repo,
    )

    try:
        branches = list_github_branches(
            db=db,
            user_id=current_user.id,
            repository_full_name=repository_full_name,
        )

        return {
            "total": len(branches),
            "branches": branches,
        }

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(error),
        )


# ---------------------------------------------------------
# REPOSITORY COMMITS
# ---------------------------------------------------------

@router.get(
    "/repositories/{owner}/{repo}/commits"
)
def github_repository_commits(
    owner: str,
    repo: str,
    branch: str | None = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Retrieve commits from a GitHub repository."""

    repository_full_name = build_repository_full_name(
        owner,
        repo,
    )

    try:
        commits = list_github_commits(
            db=db,
            user_id=current_user.id,
            repository_full_name=repository_full_name,
            branch=branch,
        )

        return {
            "total": len(commits),
            "commits": commits,
        }

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(error),
        )


# ---------------------------------------------------------
# REPOSITORY PULL REQUESTS
# ---------------------------------------------------------

@router.get(
    "/repositories/{owner}/{repo}/pull-requests"
)
def github_repository_pull_requests(
    owner: str,
    repo: str,
    state: str = "open",
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Retrieve pull requests from a GitHub repository."""

    repository_full_name = build_repository_full_name(
        owner,
        repo,
    )

    try:
        pull_requests = list_github_pull_requests(
            db=db,
            user_id=current_user.id,
            repository_full_name=repository_full_name,
            state=state,
        )

        return {
            "total": len(pull_requests),
            "pull_requests": pull_requests,
        }

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(error),
        )


# ---------------------------------------------------------
# REPOSITORY FILE CONTENTS
# ---------------------------------------------------------

@router.get(
    "/repositories/{owner}/{repo}/file"
)
def github_repository_file(
    owner: str,
    repo: str,
    file_path: str = Query(...),
    branch: str | None = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Retrieve a text file from a GitHub repository."""

    repository_full_name = build_repository_full_name(
        owner,
        repo,
    )

    try:
        return get_github_file_contents(
            db=db,
            user_id=current_user.id,
            repository_full_name=repository_full_name,
            file_path=file_path,
            branch=branch,
        )

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(error),
        )


# ---------------------------------------------------------
# REPOSITORY FILE TREE
# ---------------------------------------------------------

@router.get(
    "/repositories/{owner}/{repo}/tree"
)
def github_repository_file_tree(
    owner: str,
    repo: str,
    branch: str | None = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Retrieve the recursive file tree of a GitHub repository."""

    repository_full_name = build_repository_full_name(
        owner,
        repo,
    )

    try:
        return get_github_file_tree(
            db=db,
            user_id=current_user.id,
            repository_full_name=repository_full_name,
            branch=branch,
        )

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(error),
        )


# ---------------------------------------------------------
# REPOSITORY PROGRAMMING LANGUAGES
# ---------------------------------------------------------

@router.get(
    "/repositories/{owner}/{repo}/languages"
)
def github_repository_languages(
    owner: str,
    repo: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Retrieve programming languages used in a GitHub repository."""

    repository_full_name = build_repository_full_name(
        owner,
        repo,
    )

    try:
        return get_github_repository_languages(
            db=db,
            user_id=current_user.id,
            repository_full_name=repository_full_name,
        )

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(error),
        )


# ---------------------------------------------------------
# REPOSITORY CONTRIBUTORS
# ---------------------------------------------------------

@router.get(
    "/repositories/{owner}/{repo}/contributors"
)
def github_repository_contributors(
    owner: str,
    repo: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Retrieve contributors of a GitHub repository."""

    repository_full_name = build_repository_full_name(
        owner,
        repo,
    )

    try:
        contributors = list_github_contributors(
            db=db,
            user_id=current_user.id,
            repository_full_name=repository_full_name,
        )

        return {
            "total": len(contributors),
            "contributors": contributors,
        }

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(error),
        )


# ---------------------------------------------------------
# REPOSITORY RELEASES
# ---------------------------------------------------------

@router.get(
    "/repositories/{owner}/{repo}/releases"
)
def github_repository_releases(
    owner: str,
    repo: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Retrieve releases from a GitHub repository."""

    repository_full_name = build_repository_full_name(
        owner,
        repo,
    )

    try:
        releases = list_github_releases(
            db=db,
            user_id=current_user.id,
            repository_full_name=repository_full_name,
        )

        return {
            "total": len(releases),
            "releases": releases,
        }

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(error),
        )


# ---------------------------------------------------------
# REPOSITORY TAGS
# ---------------------------------------------------------

@router.get(
    "/repositories/{owner}/{repo}/tags"
)
def github_repository_tags(
    owner: str,
    repo: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Retrieve tags from a GitHub repository."""

    repository_full_name = build_repository_full_name(
        owner,
        repo,
    )

    try:
        tags = list_github_tags(
            db=db,
            user_id=current_user.id,
            repository_full_name=repository_full_name,
        )

        return {
            "total": len(tags),
            "tags": tags,
        }

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(error),
        )
