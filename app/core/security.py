from datetime import datetime, timedelta, timezone

import jwt
from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.auth.models import User
from app.core.config import settings
from app.core.database import get_db
from app.core.errors import ApiError

bearer = HTTPBearer(auto_error=False)


def create_token(user):
    expires = datetime.now(timezone.utc) + timedelta(minutes=30)
    return jwt.encode({"sub": str(user.id), "exp": expires}, settings.jwt_secret, algorithm="HS256")


def require(*roles):
    def check(cred: HTTPAuthorizationCredentials | None = Depends(bearer), db: Session = Depends(get_db)):
        try:
            payload = jwt.decode(cred.credentials, settings.jwt_secret, algorithms=["HS256"])
            user = db.get(User, payload["sub"])
        except (AttributeError, KeyError, jwt.InvalidTokenError):
            user = None
        if not user or not user.is_active:
            raise ApiError(401, "UNAUTHENTICATED", "Missing, invalid or expired token.")
        if user.role not in roles:
            raise ApiError(403, "FORBIDDEN", "Your role cannot perform this action.")
        return user
    return check