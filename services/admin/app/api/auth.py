"""Authentication endpoints."""
from __future__ import annotations

import uuid
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from toofan_shared.db import get_session
from toofan_shared.logging import get_logger
from toofan_shared.models.user import User
from toofan_shared.schemas.user import LoginIn, TokenOut, UserOut
from app.services.security import verify_password, create_access_token, decode_access_token

router = APIRouter()
log = get_logger(__name__)


def _to_user_out(user: User, roles: list[str] | None = None) -> UserOut:
    return UserOut(
        id=user.id,
        email=user.email,
        full_name=user.full_name,
        is_active=user.is_active,
        # Pydantic will coerce strings back to Role enum
        roles=roles or [],
        last_login_at=user.last_login_at,
    )


@router.post("/login", response_model=TokenOut)
async def login(payload: LoginIn, session: AsyncSession = Depends(get_session)) -> TokenOut:
    stmt = select(User).where(User.email == payload.email)
    result = await session.execute(stmt)
    user = result.scalar_one_or_none()
    if not user or not verify_password(payload.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    if not user.is_active:
        raise HTTPException(status_code=403, detail="Account disabled")

    user.last_login_at = datetime.now(timezone.utc)
    await session.flush()
    # Re-fetch to refresh updated_at
    user = await session.get(User, user.id)

    # For dev: derive roles from a column or default to ["admin"] for the first user
    # In production this would be a proper role lookup
    roles = ["admin"] if "admin" in user.email.lower() else ["editor"]
    token = create_access_token(user.id, roles)

    log.info("auth.login", user_id=str(user.id), email=user.email)
    return TokenOut(
        access_token=token,
        expires_in=3600,
        user=_to_user_out(user, roles=roles),
    )


@router.get("/me", response_model=UserOut)
async def me(
    token: str,
    session: AsyncSession = Depends(get_session),
) -> UserOut:
    payload = decode_access_token(token)
    user_id = uuid.UUID(payload["sub"])
    user = await session.get(User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    roles = payload.get("roles", [])
    return _to_user_out(user, roles=roles)
