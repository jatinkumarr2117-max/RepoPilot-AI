
from uuid import UUID

from sqlalchemy.orm import Session
from github.GithubException import GithubException

from app.services.github import get_github_client
from app.services.github_account import get_github_account
from app.services.github_token import decrypt_github_token


def get_github_repository_details(
    db: Session,
    user_id: UUID,
    repository_full_name: str,
) -> dict:
    if not repository_full_name or "/" not in repository_full_name:
        raise ValueError("A valid repository name in owner/repo format is required")

    account = get_github_account(db=db, user_id=user_id)

    if not account:
        raise ValueError("GitHub account is not connected")

    access_token = decrypt_github_token(account.encrypted_access_token)
    github_client = get_github_client(access_token)

    try:
        repository = github_client.get_repo(repository_full_name)

        return {
            "github_repository_id": repository.id,
            "name": repository.name,
            "full_name": repository.full_name,
            "description": repository.description,
            "private": repository.private,
            "html_url": repository.html_url,
            "default_branch": repository.default_branch,
            "language": repository.language,
            "stars": repository.stargazers_count,
            "forks": repository.forks_count,
            "open_issues": repository.open_issues_count,
            "created_at": (
                repository.created_at.isoformat()
                if repository.created_at
                else None
            ),
            "updated_at": (
                repository.updated_at.isoformat()
                if repository.updated_at
                else None
            ),
        }

    except GithubException:
        raise ValueError("Unable to retrieve repository details")

    finally:
        github_client.close()
