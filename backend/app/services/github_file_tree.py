
from uuid import UUID

from sqlalchemy.orm import Session
from github.GithubException import GithubException

from app.services.github import get_github_client
from app.services.github_account import get_github_account
from app.services.github_token import decrypt_github_token


def get_github_file_tree(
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

        branch_name = branch or repository.default_branch
        branch_data = repository.get_branch(branch_name)

        tree = repository.get_git_tree(
            branch_data.commit.sha,
            recursive=True,
        )

        results = []

        for item in tree.tree[:5000]:
            results.append({
                "path": item.path,
                "type": item.type,
                "sha": item.sha,
                "size": item.size,
                "url": item.url,
            })

        return results

    except GithubException:
        raise ValueError("Unable to retrieve repository file tree")

    finally:
        github_client.close()
