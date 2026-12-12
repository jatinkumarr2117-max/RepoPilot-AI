from datetime import datetime, timezone
from itertools import islice
from uuid import UUID

from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError
from github.GithubException import GithubException

from app.models.repository import Repository

from app.services.github import get_github_client
from app.services.github_account import get_github_account
from app.services.github_token import decrypt_github_token


MAX_REPOSITORIES_PER_SYNC = 500


def list_github_repositories(
    db: Session,
    user_id: UUID,
) -> list[dict]:
    """
    Fetch GitHub repositories and synchronize them with PostgreSQL.

    Supports paginated GitHub results and processes up to 500
    repositories per synchronization.
    Each RepoPilot user maintains their own repository records.
    """

    account = get_github_account(
        db=db,
        user_id=user_id,
    )

    if not account:
        raise ValueError("No GitHub account is connected")

    access_token = decrypt_github_token(
        account.encrypted_access_token
    )

    github_client = get_github_client(access_token)

    try:
        github_user = github_client.get_user()

        repositories = github_user.get_repos(
            sort="updated",
            direction="desc",
        )

        repository_list = []

        for github_repository in islice(
            repositories,
            MAX_REPOSITORIES_PER_SYNC,
        ):
            github_repository_id = github_repository.id

            repository = (
                db.query(Repository)
                .filter(
                    Repository.owner_id == user_id,
                    Repository.provider == "github",
                    Repository.github_repository_id
                    == github_repository_id,
                )
                .first()
            )

            updated_at = github_repository.updated_at

            if updated_at and updated_at.tzinfo is None:
                updated_at = updated_at.replace(
                    tzinfo=timezone.utc
                )

            sync_time = datetime.now(timezone.utc)

            if repository:
                # Update an existing repository.
                repository.name = github_repository.name
                repository.full_name = github_repository.full_name
                repository.description = github_repository.description
                repository.repository_url = github_repository.html_url
                repository.is_private = github_repository.private
                repository.default_branch = (
                    github_repository.default_branch or "main"
                )
                repository.github_updated_at = updated_at
                repository.last_synced_at = sync_time

            else:
                # Create a new repository record.
                repository = Repository(
                    owner_id=user_id,
                    github_repository_id=github_repository_id,
                    name=github_repository.name,
                    full_name=github_repository.full_name,
                    description=github_repository.description,
                    repository_url=github_repository.html_url,
                    provider="github",
                    is_private=github_repository.private,
                    default_branch=(
                        github_repository.default_branch or "main"
                    ),
                    github_updated_at=updated_at,
                    last_synced_at=sync_time,
                )

                db.add(repository)

            repository_list.append({
                "github_repository_id": github_repository_id,
                "name": github_repository.name,
                "full_name": github_repository.full_name,
                "description": github_repository.description,
                "private": github_repository.private,
                "html_url": github_repository.html_url,
                "default_branch": github_repository.default_branch,
                "updated_at": (
                    updated_at.isoformat()
                    if updated_at
                    else None
                ),
            })

        db.commit()

        return repository_list

    except GithubException as error:
        db.rollback()
        raise ValueError(
            "Unable to retrieve GitHub repositories"
        ) from error

    except SQLAlchemyError as error:
        db.rollback()
        raise ValueError(
            "Unable to synchronize repositories with the database"
        ) from error

    except Exception:
        db.rollback()
        raise

    finally:
        github_client.close()