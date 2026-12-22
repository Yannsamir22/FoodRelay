import os

os.environ.setdefault("DATABASE_URL", "postgresql+psycopg://food:test@localhost/food")
os.environ.setdefault("JWT_SECRET", "test-only")
os.environ.setdefault("HANDOFF_SECRET", "test-only")
