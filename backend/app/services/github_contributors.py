from uuid import UUID

from sqlalchemy.orm import Session
from github.GithubException import GithubException

from app.services.github import get_github_client
from app.services.github_account import get_github_account
from app.services.github_token import decrypt_github_token


def get_github_contributors(
    db: Session,
    user_id: UUID,
    repository_full_name: str,
) -> list[dict]:
    """Retrieve contributors of a GitHub repository."""

    if (
        not repository_full_name
        or "/" not in repository_full_name
    ):
        raise ValueError(
            "A valid repository name in owner/repo format is required"
        )

    account = get_github_account(
        db=db,
        user_id=user_id,
    )

    if not account:
        raise ValueError("GitHub account is not connected")

    access_token = decrypt_github_token(
        account.encrypted_access_token
    )

    github_client = get_github_client(access_token)

    try:
        repository = github_client.get_repo(
            repository_full_name
        )

        contributors = repository.get_contributors()

        contributor_list = []

        for contributor in contributors:
            contributor_list.append({
                "username": contributor.login,
                "profile_url": contributor.html_url,
                "avatar_url": contributor.avatar_url,
                "contributions": contributor.contributions,
            })

        return contributor_list

    except GithubException as error:
        raise ValueError(
            "Unable to retrieve repository contributors"
        ) from error

    finally:
        github_client.close()