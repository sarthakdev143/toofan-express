"""Shared FastAPI dependencies for auth and RBAC."""
from __future__ import annotations

import uuid
from collections.abc import Awaitable, Callable
from typing import Any

from fastapi import Depends, HTTPException, Request, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from toofan_shared.logging import get_logger
from toofan_shared.models.user import Role
from app.services.security import decode_access_token

log = get_logger(__name__)
bearer_scheme = HTTPBearer(auto_error=False)


async def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
) -> dict:
    if not credentials:
        raise HTTPException(status_code=401, detail="Not authenticated")
    payload = decode_access_token(credentials.credentials)
    return {
        "user_id": uuid.UUID(payload["sub"]),
        "roles": payload.get("roles", []),
        "raw_token": credentials.credentials,
    }


def require_roles(*allowed_roles: Role) -> Callable:
    """Dependency factory: require the user to have at least one of the roles."""
    async def _check(user: dict = Depends(get_current_user)) -> dict:
        user_roles = set(user.get("roles", []))
        if not user_roles.intersection({r.value for r in allowed_roles}):
            log.warning("auth.forbidden", user_id=str(user["user_id"]), required=[r.value for r in allowed_roles], had=list(user_roles))
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Requires one of: {[r.value for r in allowed_roles]}",
            )
        return user
    return _check


# Common role gates
require_admin = require_roles(Role.ADMIN)
require_editor = require_roles(Role.ADMIN, Role.EDITOR)
require_reporter = require_roles(Role.ADMIN, Role.EDITOR, Role.REPORTER)
require_operator = require_roles(Role.ADMIN, Role.OPERATOR)
