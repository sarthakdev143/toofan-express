"""User CRUD endpoints (admin-only)."""
from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, EmailStr, Field
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from toofan_shared.db import get_session
from toofan_shared.logging import get_logger
from toofan_shared.models.user import User, Role
from toofan_shared.schemas.user import UserOut
from app.services.security import hash_password

router = APIRouter()
log = get_logger(__name__)


class UserCreate(BaseModel):
    email: EmailStr
    full_name: str = Field(min_length=1, max_length=128)
    password: str = Field(min_length=8)
    roles: list[Role] = Field(default_factory=lambda: [Role.REPORTER])


def _to_user_out(user: User, roles: list[Role] | None = None) -> UserOut:
    """Build UserOut without triggering lazy loads on user.roles."""
    return UserOut(
        id=user.id,
        email=user.email,
        full_name=user.full_name,
        is_active=user.is_active,
        roles=roles or [],
        last_login_at=user.last_login_at,
    )


@router.post("", response_model=UserOut, status_code=201)
async def create_user(
    payload: UserCreate,
    session: AsyncSession = Depends(get_session),
) -> UserOut:
    existing = await session.scalar(select(User).where(User.email == payload.email))
    if existing:
        raise HTTPException(status_code=409, detail="Email already registered")

    user = User(
        email=payload.email,
        full_name=payload.full_name,
        password_hash=hash_password(payload.password),
    )
    session.add(user)
    await session.flush()
    # Re-fetch to refresh created_at/updated_at
    user = await session.get(User, user.id)
    log.info("user.created", user_id=str(user.id), email=user.email)
    return _to_user_out(user, roles=payload.roles)


@router.get("", response_model=list[UserOut])
async def list_users(session: AsyncSession = Depends(get_session)) -> list[UserOut]:
    result = await session.execute(select(User).order_by(User.created_at.desc()))
    return [_to_user_out(u) for u in result.scalars().all()]


@router.get("/{user_id}", response_model=UserOut)
async def get_user(user_id: uuid.UUID, session: AsyncSession = Depends(get_session)) -> UserOut:
    user = await session.get(User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return _to_user_out(user)


@router.delete("/{user_id}", status_code=204)
async def deactivate_user(
    user_id: uuid.UUID,
    session: AsyncSession = Depends(get_session),
) -> None:
    user = await session.get(User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    user.is_active = False
    await session.flush()
    log.info("user.deactivated", user_id=str(user_id))
