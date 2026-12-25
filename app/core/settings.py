from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent.parent ### /home/turdiali/Projects/fastapi-session-auth/

DEBUG = True

DATABASE_URL = f"sqlite:///{BASE_DIR}/auth.db" # db url

SESSION_EXPIRE_DAYS = 7 # session umri

COOKIE_SECURE = False  # Production'da HTTPS uchun True

TITLE = "Fast API Session Auth"

DESCRIPTION = "Fast API Session Authentication"

VERSION = "1.0.0"

"""
Loyiha ma'lumotlari fayli
"""
