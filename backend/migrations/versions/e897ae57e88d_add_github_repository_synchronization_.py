"""add GitHub repository synchronization fields

Revision ID: e897ae57e88d
Revises: 494d428489ca
Create Date: 2026-12-05 17:18:28.705239
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "e897ae57e88d"
down_revision: Union[str, Sequence[str], None] = "494d428489ca"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Create GitHub account connections table.
    op.create_table(
        "github_accounts",
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("user_id", sa.UUID(), nullable=False),
        sa.Column("github_user_id", sa.BigInteger(), nullable=False),
        sa.Column("github_username", sa.String(length=100), nullable=False),
        sa.Column(
            "encrypted_access_token",
            sa.String(length=1000),
            nullable=False,
        ),
        sa.Column("scopes", sa.String(length=500), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(
            ["user_id"],
            ["users.id"],
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id"),
    )

    op.create_index(
        "ix_github_accounts_github_user_id",
        "github_accounts",
        ["github_user_id"],
        unique=True,
    )

    op.create_index(
        "ix_github_accounts_user_id",
        "github_accounts",
        ["user_id"],
        unique=True,
    )

    # Add GitHub synchronization fields to repositories.
    op.add_column(
        "repositories",
        sa.Column(
            "github_repository_id",
            sa.BigInteger(),
            nullable=True,
        ),
    )

    op.add_column(
        "repositories",
        sa.Column(
            "full_name",
            sa.String(length=500),
            nullable=True,
        ),
    )

    op.add_column(
        "repositories",
        sa.Column(
            "description",
            sa.Text(),
            nullable=True,
        ),
    )

    # Temporary default protects existing repository records.
    op.add_column(
        "repositories",
        sa.Column(
            "is_private",
            sa.Boolean(),
            server_default=sa.false(),
            nullable=False,
        ),
    )

    # Remove the database default after existing rows are populated.
    op.alter_column(
        "repositories",
        "is_private",
        server_default=None,
    )

    op.add_column(
        "repositories",
        sa.Column(
            "github_updated_at",
            sa.DateTime(timezone=True),
            nullable=True,
        ),
    )

    op.add_column(
        "repositories",
        sa.Column(
            "last_synced_at",
            sa.DateTime(timezone=True),
            nullable=True,
        ),
    )

    op.create_unique_constraint(
        "uq_repository_owner_provider_github_id",
        "repositories",
        [
            "owner_id",
            "provider",
            "github_repository_id",
        ],
    )


def downgrade() -> None:
    op.drop_constraint(
        "uq_repository_owner_provider_github_id",
        "repositories",
        type_="unique",
    )

    op.drop_column("repositories", "last_synced_at")
    op.drop_column("repositories", "github_updated_at")
    op.drop_column("repositories", "is_private")
    op.drop_column("repositories", "description")
    op.drop_column("repositories", "full_name")
    op.drop_column("repositories", "github_repository_id")

    op.drop_index(
        "ix_github_accounts_user_id",
        table_name="github_accounts",
    )

    op.drop_index(
        "ix_github_accounts_github_user_id",
        table_name="github_accounts",
    )

    op.drop_table("github_accounts")