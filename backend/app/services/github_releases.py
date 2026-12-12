
from uuid import UUID

from sqlalchemy.orm import Session
from github.GithubException import GithubException

from app.services.github import get_github_client
from app.services.github_account import get_github_account
from app.services.github_token import decrypt_github_token


def get_github_releases(
    db: Session,
    user_id: UUID,
    repository_full_name: str,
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
        releases = repository.get_releases()

        results = []

        for release in releases[:100]:
            results.append({
                "id": release.id,
                "tag_name": release.tag_name,
                "title": release.title,
                "body": release.body,
                "draft": release.draft,
                "prerelease": release.prerelease,
                "author": (
                    release.author.login
                    if release.author
                    else None
                ),
                "created_at": (
                    release.created_at.isoformat()
                    if release.created_at
                    else None
                ),
                "published_at": (
                    release.published_at.isoformat()
                    if release.published_at
                    else None
                ),
                "html_url": release.html_url,
            })

        return results

    except GithubException:
        raise ValueError("Unable to retrieve repository releases")

    finally:
        github_client.close()
