"""Authentication, password hashing, signed tokens, and RBAC dependencies."""

import base64
import hashlib
import hmac
import json
import secrets
from datetime import datetime, timedelta, timezone
from typing import Callable

from fastapi import Depends
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from core.config import get_settings
from core.database import get_db
from core.errors import ForbiddenError, UnauthorizedError

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/login", auto_error=False)


def hash_password(password: str) -> str:
    """Hash password with PBKDF2-HMAC-SHA256 and a random 16-byte salt."""
    salt = secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), salt.encode("utf-8"), 100_000
    ).hex()
    return f"{salt}${digest}"


def verify_password(password: str, stored_hash: str) -> bool:
    """Verify a plaintext password against a stored PBKDF2-HMAC-SHA256 hash."""
    try:
        salt, expected_digest = stored_hash.split("$", 1)
    except ValueError:
        return False
    candidate = hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), salt.encode("utf-8"), 100_000
    ).hex()
    return hmac.compare_digest(candidate, expected_digest)


def _b64url_encode(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode("ascii")


def _b64url_decode(data: str) -> bytes:
    padding = "=" * (-len(data) % 4)
    return base64.urlsafe_b64decode(data + padding)


def create_access_token(user_id: int, email: str, role: str) -> str:
    """Create an HMAC-SHA256 signed JWT-compatible access token."""
    settings = get_settings()
    header = _b64url_encode(json.dumps({"alg": "HS256", "typ": "JWT"}).encode())
    exp = datetime.now(timezone.utc) + timedelta(
        minutes=settings.access_token_expire_minutes
    )
    payload_dict = {
        "sub": str(user_id),
        "email": email,
        "role": role,
        "exp": int(exp.timestamp()),
    }
    payload = _b64url_encode(json.dumps(payload_dict).encode())
    signing_input = f"{header}.{payload}".encode("ascii")
    sig = hmac.new(
        settings.secret_key.encode("utf-8"), signing_input, hashlib.sha256
    ).digest()
    return f"{header}.{payload}.{_b64url_encode(sig)}"


def decode_access_token(token: str) -> dict:
    """Validate signature and expiration of an access token."""
    settings = get_settings()
    parts = token.split(".")
    if len(parts) != 3:
        raise UnauthorizedError("Invalid authentication token")
    header, payload, signature = parts
    signing_input = f"{header}.{payload}".encode("ascii")
    expected_sig = _b64url_encode(
        hmac.new(
            settings.secret_key.encode("utf-8"), signing_input, hashlib.sha256
        ).digest()
    )
    if not hmac.compare_digest(signature, expected_sig):
        raise UnauthorizedError("Invalid token signature")
    try:
        claims = json.loads(_b64url_decode(payload).decode("utf-8"))
    except Exception as exc:
        raise UnauthorizedError("Malformed token payload") from exc
    if int(claims.get("exp", 0)) < int(datetime.now(timezone.utc).timestamp()):
        raise UnauthorizedError("Token has expired")
    return claims


def get_current_user(
    token: str | None = Depends(oauth2_scheme),
    db: Session = Depends(get_db),
):
    """Resolve authenticated active user from Bearer token."""
    if not token:
        raise UnauthorizedError("Missing Bearer access token")
    claims = decode_access_token(token)
    from models.entities import User  # local import avoids circularity

    user = db.get(User, int(claims["sub"]))
    if not user or not user.is_active:
        raise UnauthorizedError("User account is inactive or not found")
    return user


def require_roles(*allowed_roles: str) -> Callable:
    """Dependency factory enforcing role-based access control."""

    def _dependency(current_user=Depends(get_current_user)):
        role_name = current_user.role.name if current_user.role else ""
        if role_name not in allowed_roles:
            raise ForbiddenError(
                f"Role '{role_name}' is not authorized for this operation"
            )
        return current_user

    return _dependency
