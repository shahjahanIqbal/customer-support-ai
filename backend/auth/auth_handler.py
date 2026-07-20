"""Module 1 - User Authentication (JWT-based, Module 1 features: login, register, session mgmt)."""
from datetime import datetime, timedelta
from typing import Optional
import jwt
from passlib.context import CryptContext

from backend.config import settings
from backend.database.mongo_client import create_user, find_user_by_email

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_password(password: str) -> str:
    return pwd_context.hash(password[:72])


def verify_password(plain: str, hashed: str) -> bool:
    return pwd_context.verify(plain[:72], hashed)


def register_user(name: str, email: str, password: str) -> dict:
    if find_user_by_email(email):
        raise ValueError("A user with this email already exists.")
    user_doc = {"name": name, "email": email, "password_hash": hash_password(password),
                "created_at": datetime.utcnow()}
    create_user(user_doc)
    return user_doc


def authenticate_user(email: str, password: str) -> Optional[dict]:
    user = find_user_by_email(email)
    if not user or not verify_password(password, user["password_hash"]):
        return None
    return user


def create_access_token(email: str) -> str:
    expire = datetime.utcnow() + timedelta(minutes=settings.JWT_EXPIRE_MINUTES)
    payload = {"sub": email, "exp": expire}
    return jwt.encode(payload, settings.JWT_SECRET, algorithm=settings.JWT_ALGORITHM)


def decode_access_token(token: str) -> Optional[str]:
    try:
        payload = jwt.decode(token, settings.JWT_SECRET, algorithms=[settings.JWT_ALGORITHM])
        return payload.get("sub")
    except jwt.PyJWTError:
        return None
