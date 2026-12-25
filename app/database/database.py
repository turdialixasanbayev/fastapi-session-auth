from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from ..core.settings import DATABASE_URL


engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False},
)  # db matori engine


SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False,
)  # db bilan aloqa


def get_db():
    """
    bazaga ulanish aloqa tizimi sessionlocal orqali har bir sorov alohida aloqa kanali orqali sorov tugasa aloqa yopiladi
    """

    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()
