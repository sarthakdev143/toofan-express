"""Password hashing and JWT utilities."""
from __future__ import annotations

import hashlib
import hmac
import secrets
import uuid
from datetime import datetime, timedelta, timezone

from jose import JWTError, jwt

from toofan_shared.config import get_settings
from toofan_shared.exceptions import AuthenticationError


def hash_password(password: str) -> str:
    """Simple PBKDF2-HMAC-SHA256 hash (no external bcrypt dependency).

    Format: algo$iterations$salt$hash
    """
    iterations = 100_000
    salt = secrets.token_hex(16)
    h = hashlib.pbkdf2_hmac("sha256", password.encode(), salt.encode(), iterations)
    return f"pbkdf2_sha256${iterations}${salt}${h.hex()}"


def verify_password(plain: str, hashed: str) -> bool:
    try:
        algo, iterations_str, salt, stored_hash = hashed.split("$")
        if algo != "pbkdf2_sha256":
            return False
        iterations = int(iterations_str)
        h = hashlib.pbkdf2_hmac("sha256", plain.encode(), salt.encode(), iterations)
        return hmac.compare_digest(h.hex(), stored_hash)
    except (ValueError, AttributeError):
        return False


def create_access_token(user_id: uuid.UUID, roles: list[str]) -> str:
    settings = get_settings()
    now = datetime.now(timezone.utc)
    expire = now + timedelta(minutes=settings.jwt_ttl_minutes)
    payload = {
        "sub": str(user_id),
        "roles": roles,
        "iat": now,
        "exp": expire,
        "iss": "toofan-admin",
    }
    return jwt.encode(payload, settings.jwt_secret, algorithm=settings.jwt_algorithm)


def decode_access_token(token: str) -> dict:
    settings = get_settings()
    try:
        return jwt.decode(token, settings.jwt_secret, algorithms=[settings.jwt_algorithm])
    except JWTError as e:
        raise AuthenticationError(f"Invalid token: {e}")
