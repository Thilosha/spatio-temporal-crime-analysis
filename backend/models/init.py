from sqlalchemy.orm import DeclarativeMeta
from db import Base  # shares metadata with the app [web:10]

# Expose Base so Alembic or scripts can import metadata. [web:10]
__all__ = ["Base"]
