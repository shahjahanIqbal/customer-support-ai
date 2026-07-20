"""Module 1 - Auth REST endpoints."""
from fastapi import APIRouter, HTTPException
from backend.models.schemas import UserRegister, UserLogin, TokenResponse
from backend.auth.auth_handler import register_user, authenticate_user, create_access_token

router = APIRouter(prefix="/api/auth", tags=["Authentication"])


@router.post("/register", response_model=TokenResponse)
def register(payload: UserRegister):
    try:
        user = register_user(payload.name, payload.email, payload.password)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    token = create_access_token(user["email"])
    return TokenResponse(access_token=token, user_name=user["name"])


@router.post("/login", response_model=TokenResponse)
def login(payload: UserLogin):
    user = authenticate_user(payload.email, payload.password)
    if not user:
        raise HTTPException(status_code=401, detail="Invalid email or password")
    token = create_access_token(user["email"])
    return TokenResponse(access_token=token, user_name=user["name"])
