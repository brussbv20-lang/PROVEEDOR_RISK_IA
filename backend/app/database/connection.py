from collections.abc import Generator
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from app.core.config import DATABASE_URL, DB_MAX_OVERFLOW, DB_POOL_SIZE
_is_sqlite = DATABASE_URL.startswith("sqlite")
connect_args = {"check_same_thread": False} if _is_sqlite else {}
opts = {"pool_pre_ping": True, "echo": False}
if not _is_sqlite:
    opts.update(pool_size=DB_POOL_SIZE, max_overflow=DB_MAX_OVERFLOW)
engine = create_engine(DATABASE_URL, connect_args=connect_args, **opts)
SessionLocal = sessionmaker(bind=engine, class_=Session, autocommit=False, autoflush=False, expire_on_commit=False)
def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
