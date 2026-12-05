
from uuid import UUID

from sqlalchemy.orm import Session
from github.GithubException import GithubException

from app.services.github import get_github_client
from app.services.github_account import get_github_account
from app.services.github_token import decrypt_github_token


def get_github_pull_requests(
    db: Session,
    user_id: UUID,
    repository_full_name: str,
    state: str = "open",
) -> list[dict]:
    if not repository_full_name or "/" not in repository_full_name:
        raise ValueError("A valid repository name in owner/repo format is required")

    if state not in ["open", "closed", "all"]:
        raise ValueError("State must be open, closed, or all")

    account = get_github_account(db=db, user_id=user_id)

    if not account:
        raise ValueError("GitHub account is not connected")

    access_token = decrypt_github_token(account.encrypted_access_token)
    github_client = get_github_client(access_token)

    try:
        repository = github_client.get_repo(repository_full_name)
        pull_requests = repository.get_pulls(state=state)

        results = []

        for pull_request in pull_requests[:100]:
            results.append({
                "number": pull_request.number,
                "title": pull_request.title,
                "body": pull_request.body,
                "state": pull_request.state,
                "author": (
                    pull_request.user.login
                    if pull_request.user
                    else None
                ),
                "html_url": pull_request.html_url,
                "head": pull_request.head.ref,
                "base": pull_request.base.ref,
                "created_at": (
                    pull_request.created_at.isoformat()
                    if pull_request.created_at
                    else None
                ),
                "updated_at": (
                    pull_request.updated_at.isoformat()
                    if pull_request.updated_at
                    else None
                ),
                "merged": pull_request.merged,
            })

        return results

    except GithubException:
        raise ValueError("Unable to retrieve repository pull requests")

    finally:
        github_client.close()
