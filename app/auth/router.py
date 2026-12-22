from argon2 import PasswordHasher
from argon2.exceptions import VerificationError
from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.auth.models import User
from app.core.database import get_db
from app.core.errors import ApiError
from app.core.security import create_token

router = APIRouter(tags=["auth"])
hasher = PasswordHasher()


class Login(BaseModel):
    email: str
    password: str


@router.post("/auth/login")
def login(body: Login, db: Session = Depends(get_db)):
    user = db.scalar(select(User).where(func.lower(User.email) == body.email.lower()))
    try:
        ok = bool(user) and user.is_active and hasher.verify(user.password_hash, body.password)
    except VerificationError:
        ok = False
    if not ok:
        raise ApiError(401, "UNAUTHENTICATED", "Wrong email or password.")
    return {"access_token": create_token(user), "token_type": "bearer"}