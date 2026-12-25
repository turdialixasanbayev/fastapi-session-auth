from fastapi import FastAPI

from .core import settings

from .database.base import Base
from .database.database import engine

from .models.user import User
from .models.session import Session

from .routers.auth import router as auth_router
from .routers.user import router as user_router


"""
Bazada jadval yaratilishi uchun model import qilinadi
"""


Base.metadata.create_all(bind=engine)


app = FastAPI(
    title=settings.TITLE,
    description=settings.DESCRIPTION,
    version=settings.VERSION,
    debug=settings.DEBUG,
)

app.include_router(auth_router)
app.include_router(user_router)


@app.get('/')
def root():
    return {
        "message": "FastAPI started!",
    }
