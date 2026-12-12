
from uuid import UUID

from sqlalchemy.orm import Session
from github.GithubException import GithubException

from app.services.github import get_github_client
from app.services.github_account import get_github_account
from app.services.github_token import decrypt_github_token


def get_github_commits(
    db: Session,
    user_id: UUID,
    repository_full_name: str,
    branch: str | None = None,
) -> list[dict]:
    if not repository_full_name or "/" not in repository_full_name:
        raise ValueError("A valid repository name in owner/repo format is required")

    account = get_github_account(db=db, user_id=user_id)

    if not account:
        raise ValueError("GitHub account is not connected")

    access_token = decrypt_github_token(account.encrypted_access_token)
    github_client = get_github_client(access_token)

    try:
        repository = github_client.get_repo(repository_full_name)

        if branch:
            commits = repository.get_commits(sha=branch)
        else:
            commits = repository.get_commits()

        results = []

        for commit in commits[:100]:
            author = commit.commit.author

            results.append({
                "sha": commit.sha,
                "message": commit.commit.message,
                "author": author.name if author else None,
                "email": author.email if author else None,
                "date": (
                    author.date.isoformat()
                    if author and author.date
                    else None
                ),
                "html_url": commit.html_url,
            })

        return results

    except GithubException:
        raise ValueError("Unable to retrieve repository commits")

    finally:
        github_client.close()
