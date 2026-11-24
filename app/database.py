from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase , sessionmaker

from app.config import settings

url = settings.database_url
if url.startswith("postgres://"):
    url = url.replace("postgres://", "postgresql://", 1)
if url.startswith("postgresql://"):
    url = url.replace("postgresql://", "postgresql+psycopg2://", 1)


engine = create_engine(url)
Sessionlocal = sessionmaker(bind = engine,autoflush = False)


class Base( DeclarativeBase):
    pass


def get_db():
        db = Sessionlocal()
        try:
              yield db
        finally:
              db.close()
