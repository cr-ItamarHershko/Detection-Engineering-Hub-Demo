"""
Authentication API routes.

Handles login, registration, and user info.
"""

from fastapi import APIRouter, Depends, HTTPException, Request, status
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.auth import get_current_user
from app.models.models import User, UserRole
from app.services.auth import authenticate_user, create_access_token, hash_password
from app.services.audit import log_action

router = APIRouter()


class LoginRequest(BaseModel):
    username: str = Field(..., min_length=2, max_length=255)
    password: str = Field(..., min_length=4, max_length=255)


class RegisterRequest(BaseModel):
    username: str = Field(..., min_length=2, max_length=255)
    email: str = Field(..., min_length=5, max_length=255)
    password: str = Field(..., min_length=8, max_length=255)
    display_name: str | None = None
    role: UserRole = UserRole.VIEWER


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    username: str
    role: str


class UserResponse(BaseModel):
    id: int
    username: str
    email: str
    display_name: str | None
    role: UserRole
    is_active: bool

    class Config:
        from_attributes = True


@router.post("/login", response_model=TokenResponse)
def login(req: LoginRequest, request: Request, db: Session = Depends(get_db)):
    user = authenticate_user(db, req.username, req.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password",
        )
    token = create_access_token(user.id, user.username, user.role.value)
    # Capture real client IP — check X-Forwarded-For first (proxy/ngrok), fallback to direct
    forwarded_for = request.headers.get("X-Forwarded-For")
    client_ip = forwarded_for.split(",")[0].strip() if forwarded_for else (
        request.client.host if request.client else "unknown"
    )
    user_agent = request.headers.get("User-Agent", "")[:120]
    log_action(db, "user_login", "user", user.id, user.username, {
        "method": "password",
        "ip": client_ip,
        "user_agent": user_agent,
        "role": user.role.value,
    })
    db.commit()
    return TokenResponse(access_token=token, username=user.username, role=user.role.value)


@router.post("/register", response_model=UserResponse, status_code=201)
def register(req: RegisterRequest, db: Session = Depends(get_db)):
    # Check uniqueness
    if db.query(User).filter(User.username == req.username).first():
        raise HTTPException(status_code=400, detail="Username already taken")
    if db.query(User).filter(User.email == req.email).first():
        raise HTTPException(status_code=400, detail="Email already registered")

    user = User(
        username=req.username,
        email=req.email,
        display_name=req.display_name or req.username,
        password_hash=hash_password(req.password),
        role=req.role,
    )
    db.add(user)
    log_action(db, "user_registered", "user", None, req.username, {"role": req.role.value})
    db.commit()
    db.refresh(user)
    return user


@router.get("/me", response_model=UserResponse)
def get_me(current_user: User = Depends(get_current_user)):
    return current_user
