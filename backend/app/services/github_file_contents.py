
import base64
from uuid import UUID

from sqlalchemy.orm import Session
from github.GithubException import GithubException

from app.services.github import get_github_client
from app.services.github_account import get_github_account
from app.services.github_token import decrypt_github_token


def get_github_file_contents(
    db: Session,
    user_id: UUID,
    repository_full_name: str,
    file_path: str,
    branch: str | None = None,
) -> dict:
    if not repository_full_name or "/" not in repository_full_name:
        raise ValueError("A valid repository name in owner/repo format is required")

    if not file_path or not file_path.strip():
        raise ValueError("File path is required")

    normalized_path = file_path.replace("\\", "/")

    if ".." in normalized_path.split("/"):
        raise ValueError("Invalid file path")

    account = get_github_account(db=db, user_id=user_id)

    if not account:
        raise ValueError("GitHub account is not connected")

    access_token = decrypt_github_token(account.encrypted_access_token)
    github_client = get_github_client(access_token)

    try:
        repository = github_client.get_repo(repository_full_name)

        file_content = repository.get_contents(
            normalized_path,
            ref=branch,
        )

        if isinstance(file_content, list):
            raise ValueError("The requested path is a directory, not a file")

        if file_content.encoding != "base64" or not file_content.content:
            raise ValueError(
                "This file cannot be retrieved through the GitHub contents API"
            )

        decoded_content = base64.b64decode(
            file_content.content
        ).decode("utf-8", errors="replace")

        return {
            "name": file_content.name,
            "path": file_content.path,
            "size": file_content.size,
            "sha": file_content.sha,
            "html_url": file_content.html_url,
            "content": decoded_content,
        }

    except GithubException:
        raise ValueError("Unable to retrieve repository file contents")

    finally:
        github_client.close()
