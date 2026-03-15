import enum

from sqlalchemy import (
    Column,
    DateTime,
    Enum,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
    JSON,
    Boolean,
    CheckConstraint,
)
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.core.database import Base


class UserRole(str, enum.Enum):
    VIEWER = "viewer"
    RESEARCHER = "researcher"
    MANAGER = "manager"
    RELEASE_MANAGER = "release_manager"
    TAM = "tam"
    ADMIN = "admin"


class ReleaseType(str, enum.Enum):
    SPRINT = "sprint"
    HOT_FIX = "hot_fix"


class ReleaseStatus(str, enum.Enum):
    DRAFT = "draft"
    PENDING_PUBLISH = "pending_publish"
    PUBLISHED = "published"
    FAILED = "failed"


class RuleFormat(str, enum.Enum):
    JSON = "json"
    YARA = "yara"
    SIGMA = "sigma"
    BOSS = "boss"
    DOTNET = "dotnet"


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(255), unique=True, nullable=False)
    email = Column(String(255), unique=True, nullable=False)
    display_name = Column(String(255))
    password_hash = Column(String(255), nullable=False)
    role = Column(Enum(UserRole, values_callable=lambda x: [e.value for e in x]), nullable=False, default=UserRole.VIEWER)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class Engine(Base):
    __tablename__ = "engines"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), unique=True, nullable=False)
    description = Column(Text)
    supported_formats = Column(JSON, default=list)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class Repository(Base):
    __tablename__ = "repositories"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), unique=True, nullable=False)
    url = Column(String(500))
    engine_id = Column(Integer, ForeignKey("engines.id"), nullable=True)
    default_branch = Column(String(100), default="main")
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    engine = relationship("Engine")


class Release(Base):
    __tablename__ = "releases"
    __table_args__ = (
        Index("ix_releases_status", "status"),
        Index("ix_releases_created_at", "created_at"),
        Index("ix_releases_engine_status", "engine_id", "status"),
    )

    id = Column(Integer, primary_key=True, index=True)
    version = Column(String(50), nullable=False)
    release_type = Column(Enum(ReleaseType, values_callable=lambda x: [e.value for e in x]), nullable=False)
    status = Column(Enum(ReleaseStatus, values_callable=lambda x: [e.value for e in x]), nullable=False, default=ReleaseStatus.DRAFT)
    engine_id = Column(Integer, ForeignKey("engines.id"), nullable=True)
    repository_id = Column(Integer, ForeignKey("repositories.id"), nullable=True)
    created_by = Column(String(255), nullable=False)
    description = Column(Text)
    package_metadata = Column(JSON, default=dict)
    suggested_commit_message = Column(Text)
    git_instructions = Column(Text)
    ai_summary = Column(Text)
    # Jira fields embedded
    jira_epic_key = Column(String(50))
    jira_epic_url = Column(String(500))
    jira_epic_title = Column(String(500))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    items = relationship("ReleaseItem", back_populates="release", cascade="all, delete-orphan")
    publish_confirmation = relationship(
        "PublishConfirmation", back_populates="release", uselist=False, cascade="all, delete-orphan"
    )


class ReleaseItem(Base):
    __tablename__ = "release_items"
    __table_args__ = (
        Index("ix_release_items_release_id", "release_id"),
        Index("ix_release_items_rule_name", "rule_name"),
    )

    id = Column(Integer, primary_key=True, index=True)
    release_id = Column(Integer, ForeignKey("releases.id", ondelete="CASCADE"), nullable=False)
    rule_name = Column(String(500), nullable=False)
    rule_format = Column(Enum(RuleFormat, values_callable=lambda x: [e.value for e in x]), nullable=False)
    file_path = Column(String(1000))
    content_hash = Column(String(64))
    change_type = Column(String(20))  # added, modified, removed
    selected = Column(Boolean, default=True)
    rule_metadata = Column(JSON, default=dict)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    release = relationship("Release", back_populates="items")


class PublishConfirmation(Base):
    __tablename__ = "publish_confirmations"
    __table_args__ = (
        CheckConstraint("length(commit_hash) >= 7", name="ck_commit_hash_min_length"),
        Index("ix_publish_confirmations_commit_hash", "commit_hash"),
    )

    id = Column(Integer, primary_key=True, index=True)
    release_id = Column(Integer, ForeignKey("releases.id", ondelete="CASCADE"), unique=True, nullable=False)
    commit_hash = Column(String(64), nullable=False)
    confirmed_by = Column(String(255), nullable=False)
    verified = Column(Boolean, default=False)
    verification_details = Column(JSON, default=dict)
    confirmed_at = Column(DateTime(timezone=True), server_default=func.now())

    release = relationship("Release", back_populates="publish_confirmation")


class AuditLog(Base):
    __tablename__ = "audit_logs"
    __table_args__ = (
        Index("ix_audit_logs_created_at", "created_at"),
        Index("ix_audit_logs_entity", "entity_type", "entity_id"),
        Index("ix_audit_logs_action", "action"),
    )

    id = Column(Integer, primary_key=True, index=True)
    action = Column(String(100), nullable=False)
    entity_type = Column(String(50))
    entity_id = Column(Integer)
    actor = Column(String(255))
    details = Column(JSON, default=dict)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
