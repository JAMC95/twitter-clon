from __future__ import annotations

from datetime import datetime
from uuid import UUID, uuid4

from sqlalchemy import (
    Boolean,
    DateTime,
    ForeignKey,
    Integer,
    String,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy.dialects.postgresql import UUID as SA_UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from chirper.infrastructure.database.connection import Base


class UserModel(Base):
    __tablename__ = "users"

    id: Mapped[UUID] = mapped_column(
        SA_UUID(as_uuid=True), primary_key=True, default=uuid4
    )
    username: Mapped[str] = mapped_column(
        String(30), unique=True, nullable=False, index=True
    )
    email: Mapped[str] = mapped_column(
        String(255), unique=True, nullable=False, index=True
    )
    hashed_password: Mapped[str] = mapped_column(String(255), nullable=False)
    bio: Mapped[str] = mapped_column(
        Text, default="", nullable=False, server_default=""
    )
    followers_count: Mapped[int] = mapped_column(
        Integer, default=0, nullable=False, server_default="0"
    )
    following_count: Mapped[int] = mapped_column(
        Integer, default=0, nullable=False, server_default="0"
    )
    is_active: Mapped[bool] = mapped_column(
        Boolean, default=True, nullable=False, server_default="true"
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    tweets: Mapped[list[TweetModel]] = relationship(
        "TweetModel", back_populates="author", lazy="noload"
    )
    following: Mapped[list[FollowModel]] = relationship(
        "FollowModel",
        foreign_keys="FollowModel.follower_id",
        back_populates="follower",
        lazy="noload",
    )
    followers: Mapped[list[FollowModel]] = relationship(
        "FollowModel",
        foreign_keys="FollowModel.followed_id",
        back_populates="followed",
        lazy="noload",
    )


class TweetModel(Base):
    __tablename__ = "tweets"

    id: Mapped[UUID] = mapped_column(
        SA_UUID(as_uuid=True), primary_key=True, default=uuid4
    )
    content: Mapped[str] = mapped_column(String(280), nullable=False)
    author_id: Mapped[UUID] = mapped_column(
        SA_UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    likes_count: Mapped[int] = mapped_column(
        Integer, default=0, nullable=False, server_default="0"
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False, index=True
    )

    author: Mapped[UserModel] = relationship(
        "UserModel", back_populates="tweets", lazy="noload"
    )


class FollowModel(Base):
    __tablename__ = "follows"
    __table_args__ = (UniqueConstraint("follower_id", "followed_id", name="uq_follow"),)

    id: Mapped[UUID] = mapped_column(
        SA_UUID(as_uuid=True), primary_key=True, default=uuid4
    )
    follower_id: Mapped[UUID] = mapped_column(
        SA_UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    followed_id: Mapped[UUID] = mapped_column(
        SA_UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    follower: Mapped[UserModel] = relationship(
        "UserModel",
        foreign_keys=[follower_id],
        back_populates="following",
        lazy="noload",
    )
    followed: Mapped[UserModel] = relationship(
        "UserModel",
        foreign_keys=[followed_id],
        back_populates="followers",
        lazy="noload",
    )
