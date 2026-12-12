
import uuid

from sqlalchemy import (
    Column,
    DateTime,
    ForeignKey,
    BigInteger,
    String,
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func

from app.core.database import Base


class GitHubAccount(Base):
    __tablename__ = "github_accounts"

    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )

    user_id = Column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        unique=True,
        index=True,
    )

    github_user_id = Column(
        BigInteger,
        nullable=False,
        unique=True,
        index=True,
    )

    github_username = Column(
        String(100),
        nullable=False,
    )

    encrypted_access_token = Column(
        String(1000),
        nullable=False,
    )

    scopes = Column(
        String(500),
        nullable=True,
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )
