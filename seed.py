from sqlalchemy import select

from app.auth.models import User
from app.auth.router import hasher
from app.core.database import SessionLocal

with SessionLocal.begin() as db:
    for email, role in (("admin@demo.cm", "ADMIN"), ("client@demo.cm", "CLIENT")):
        if not db.scalar(select(User).where(User.email == email)):
            db.add(User(email=email, full_name=role.title(), role=role,
                        password_hash=hasher.hash("Demo1234!")))
print("Demo users ready")