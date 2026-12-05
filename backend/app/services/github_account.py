
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.github_account import GitHubAccount
from app.services.github_token import encrypt_github_token


def save_github_account(
    db: Session,
    user_id: UUID,
    github_user_id: int,
    github_username: str,
    access_token: str,
    scopes: str | None = None,
) -> GitHubAccount:

    if not access_token or not access_token.strip():
        raise ValueError("GitHub access token is required")

    if not github_username or not github_username.strip():
        raise ValueError("GitHub username is required")

    if not github_user_id:
        raise ValueError("Valid GitHub user ID is required")

    # Check whether this GitHub account is already linked
    # to another RepoPilot user.
    linked_account = db.scalar(
        select(GitHubAccount).where(
            GitHubAccount.github_user_id == github_user_id
        )
    )

    if linked_account and linked_account.user_id != user_id:
        raise ValueError(
            "This GitHub account is already connected to another RepoPilot account"
        )

    encrypted_token = encrypt_github_token(access_token)

    existing_account = get_github_account(
        db=db,
        user_id=user_id,
    )

    if existing_account:
        existing_account.github_user_id = github_user_id
        existing_account.github_username = github_username
        existing_account.encrypted_access_token = encrypted_token
        existing_account.scopes = scopes

        try:
            db.commit()
            db.refresh(existing_account)
            return existing_account

        except IntegrityError:
            db.rollback()
            raise ValueError(
                "This GitHub account cannot be linked because it is already connected elsewhere"
            )

        except Exception:
            db.rollback()
            raise

    new_account = GitHubAccount(
        user_id=user_id,
        github_user_id=github_user_id,
        github_username=github_username,
        encrypted_access_token=encrypted_token,
        scopes=scopes,
    )

    db.add(new_account)

    try:
        db.commit()
        db.refresh(new_account)
        return new_account

    except IntegrityError:
        db.rollback()
        raise ValueError(
            "This GitHub account is already connected to another RepoPilot account"
        )

    except Exception:
        db.rollback()
        raise


def get_github_account(
    db: Session,
    user_id: UUID,
) -> GitHubAccount | None:

    return db.scalar(
        select(GitHubAccount).where(
            GitHubAccount.user_id == user_id
        )
    )


def disconnect_github_account(
    db: Session,
    user_id: UUID,
) -> bool:

    account = get_github_account(
        db=db,
        user_id=user_id,
    )

    if not account:
        return False

    try:
        db.delete(account)
        db.commit()
        return True

    except Exception:
        db.rollback()
        raise
