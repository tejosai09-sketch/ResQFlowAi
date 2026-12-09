"""Authentication and RBAC user management routes."""

from fastapi import APIRouter, Depends
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import select
from sqlalchemy.orm import Session

from core.database import get_db
from core.errors import ConflictError, NotFoundError, UnauthorizedError
from core.security import (
    create_access_token,
    get_current_user,
    hash_password,
    require_roles,
    verify_password,
)
from models.entities import User
from repositories import operations_repo as repo
from schemas.operations import LoginRequest, TokenResponse, UserCreate, UserOut

router = APIRouter(prefix="/api", tags=["Auth & Users"])


def _to_user_out(user: User) -> UserOut:
    return UserOut(
        id=user.id,
        email=user.email,
        full_name=user.full_name,
        role=user.role.name if user.role else "VIEWER",
        is_active=user.is_active,
        created_at=user.created_at,
    )


@router.post("/auth/login", response_model=TokenResponse)
def login_oauth(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db),
) -> TokenResponse:
    """Authenticate via OAuth2 form (Swagger UI compatible) and return Bearer token."""
    user = repo.get_user_by_email(db, form_data.username)
    if not user or not verify_password(form_data.password, user.password_hash):
        raise UnauthorizedError("Invalid email or password")
    if not user.is_active:
        raise UnauthorizedError("User account is inactive")
    role_name = user.role.name if user.role else "VIEWER"
    token = create_access_token(user.id, user.email, role_name)
    repo.add_audit_log(db, "USER_LOGIN", "user", str(user.id), user.email, user.email, user.id)
    return TokenResponse(access_token=token, user=_to_user_out(user))


@router.post("/auth/token", response_model=TokenResponse)
def login_json(payload: LoginRequest, db: Session = Depends(get_db)) -> TokenResponse:
    """Authenticate via JSON body and return Bearer token."""
    user = repo.get_user_by_email(db, payload.email)
    if not user or not verify_password(payload.password, user.password_hash):
        raise UnauthorizedError("Invalid email or password")
    if not user.is_active:
        raise UnauthorizedError("User account is inactive")
    role_name = user.role.name if user.role else "VIEWER"
    token = create_access_token(user.id, user.email, role_name)
    repo.add_audit_log(db, "USER_LOGIN", "user", str(user.id), user.email, user.email, user.id)
    return TokenResponse(access_token=token, user=_to_user_out(user))


@router.get("/auth/me", response_model=UserOut)
def get_me(current_user: User = Depends(get_current_user)) -> UserOut:
    """Return currently authenticated user profile."""
    return _to_user_out(current_user)


@router.get("/users", response_model=list[UserOut])
def list_users(
    _admin: User = Depends(require_roles("ADMIN")),
    db: Session = Depends(get_db),
) -> list[UserOut]:
    """List all users (ADMIN only)."""
    users = list(db.scalars(select(User).order_by(User.id)).all())
    return [_to_user_out(u) for u in users]


@router.post("/users", response_model=UserOut, status_code=201)
def create_user(
    payload: UserCreate,
    admin: User = Depends(require_roles("ADMIN")),
    db: Session = Depends(get_db),
) -> UserOut:
    """Create a new user with an assigned role (ADMIN only)."""
    if repo.get_user_by_email(db, payload.email):
        raise ConflictError(f"User '{payload.email}' already exists")
    role = repo.get_role_by_name(db, payload.role_name.upper())
    if not role:
        raise NotFoundError("Role", payload.role_name)
    user = User(
        email=payload.email,
        full_name=payload.full_name,
        password_hash=hash_password(payload.password),
        role_id=role.id,
    )
    db.add(user)
    db.flush()
    repo.add_audit_log(
        db, "USER_CREATED", "user", str(user.id), f"{user.email} ({role.name})", admin.email, admin.id
    )
    return _to_user_out(user)
