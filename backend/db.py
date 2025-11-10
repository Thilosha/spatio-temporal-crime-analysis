from contextlib import contextmanager
from typing import Generator
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base, scoped_session
from sqlalchemy.pool import NullPool
from config import config

# Engine: use NullPool for dev simplicity; switch to a proper pool in prod. [web:10]
engine = create_engine(config.DATABASE_URL, poolclass=NullPool, future=True)  # [web:10]

# Session factory
SessionLocal = scoped_session(sessionmaker(bind=engine, autoflush=False, autocommit=False, future=True))  # [web:10]

# Declarative base (models can import Base)
Base = declarative_base()  # [web:10]

@contextmanager
def session_scope() -> Generator:
    """Provide a transactional scope around a series of operations."""  # [web:10]
    session = SessionLocal()
    try:
        yield session  # [web:10]
        session.commit()  # [web:10]
    except Exception:
        session.rollback()  # [web:10]
        raise
    finally:
        session.close()  # [web:10]


# Optional: quick health check helper
def db_ok() -> bool:
    try:
        with engine.connect() as conn:
            conn.execute("SELECT 1")  # [web:10]
        return True
    except Exception:
        return False
