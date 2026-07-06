"""User, Role, and Permission models for RBAC.

Roles:
- admin       — full system access
- editor      — editorial palette + page editor
- reporter    — content intake only
- operator    — print/press operations
- viewer      — read-only dashboards
"""
from __future__ import annotations

import enum
import uuid
from datetime import datetime

from sqlalchemy import Boolean, DateTime, Enum, ForeignKey, String, Table, Column, JSON
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import UUID

from toofan_shared.db import Base
from toofan_shared.models._mixins import PortableUUID, UUIDPKMixin, TimestampMixin


class Role(str, enum.Enum):
    ADMIN = "admin"
    EDITOR = "editor"
    REPORTER = "reporter"
    OPERATOR = "operator"
    VIEWER = "viewer"


# Many-to-many: user <-> role (a user can have multiple roles)
user_roles = Table(
    "user_roles",
    Base.metadata,
    Column("user_id", PortableUUID(), ForeignKey("users.id", ondelete="CASCADE"), primary_key=True),
    Column("role_id", PortableUUID(), ForeignKey("roles.id", ondelete="CASCADE"), primary_key=True),
)


class User(UUIDPKMixin, TimestampMixin, Base):
    __tablename__ = "users"

    email: Mapped[str] = mapped_column(String(255), unique=True, index=True, nullable=False)
    full_name: Mapped[str] = mapped_column(String(128), nullable=False)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    is_2fa_enabled: Mapped[bool] = mapped_column(Boolean, default=False)
    last_login_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    # Beats / sections this user can edit (empty = all)
    assigned_sections: Mapped[list] = mapped_column(JSON, default=list)

    roles: Mapped[list["RoleModel"]] = relationship(secondary=user_roles, back_populates="users")

    def __repr__(self) -> str:
        return f"<User {self.email!r}>"


class RoleModel(UUIDPKMixin, TimestampMixin, Base):
    __tablename__ = "roles"

    name: Mapped[Role] = mapped_column(
        Enum(Role, name="user_role"), unique=True, nullable=False
    )
    description: Mapped[str | None] = mapped_column(String(255))

    users: Mapped[list[User]] = relationship(secondary=user_roles, back_populates="roles")


class AuditLog(UUIDPKMixin, TimestampMixin, Base):
    __tablename__ = "audit_logs"

    user_id: Mapped[uuid.UUID | None] = mapped_column(
        PortableUUID(), ForeignKey("users.id"), index=True
    )
    action: Mapped[str] = mapped_column(String(64), index=True, nullable=False)  # create, update, delete, login, ...
    resource_type: Mapped[str] = mapped_column(String(64), index=True)
    resource_id: Mapped[str | None] = mapped_column(String(64))
    ip_address: Mapped[str | None] = mapped_column(String(45))
    user_agent: Mapped[str | None] = mapped_column(String(512))
    # Before/after diff (JSON)
    before: Mapped[dict | None] = mapped_column(JSON, default=None)
    after: Mapped[dict | None] = mapped_column(JSON, default=None)
    # Correlation ID for tracing across services
    trace_id: Mapped[str | None] = mapped_column(String(64), index=True)

    def __repr__(self) -> str:
        return f"<AuditLog {self.action!r} on {self.resource_type}>"
