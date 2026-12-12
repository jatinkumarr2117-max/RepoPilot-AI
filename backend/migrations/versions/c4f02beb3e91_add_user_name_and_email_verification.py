
"""add user name and email verification

Revision ID: c4f02beb3e91
Revises: e897ae57e88d
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = 'c4f02beb3e91'
down_revision: Union[str, Sequence[str], None] = 'e897ae57e88d'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Add name temporarily as nullable.
    op.add_column(
        'users',
        sa.Column('name', sa.String(length=100), nullable=True)
    )

    # Give existing users their username as their name.
    op.execute("UPDATE users SET name = username WHERE name IS NULL")

    # Make name mandatory after populating existing records.
    op.alter_column(
        'users',
        'name',
        existing_type=sa.String(length=100),
        nullable=False
    )

    # Add email verification status.
    op.add_column(
        'users',
        sa.Column(
            'email_verified',
            sa.Boolean(),
            server_default=sa.text('false'),
            nullable=False
        )
    )


def downgrade() -> None:
    op.drop_column('users', 'email_verified')
    op.drop_column('users', 'name')
