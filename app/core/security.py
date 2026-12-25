import hashlib
import secrets

from datetime import datetime, timedelta, timezone

from pwdlib import PasswordHash

from .settings import SESSION_EXPIRE_DAYS


password_hash = PasswordHash.recommended()


def hash_password(password: str) -> str:
    """
    Foydalanuvchi parolini xavfsiz hash formatiga o'tkazadi.

    Args:
        password: Hashlanishi kerak bo'lgan oddiy parol.

    Returns:
        str: Hashlangan parol qiymati.
    """
    return password_hash.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Foydalanuvchi kiritgan oddiy parolni saqlangan hash bilan tekshiradi.

    Args:
        plain_password: Foydalanuvchi kiritgan oddiy parol.
        hashed_password: Database'da saqlangan hash qiymati.

    Returns:
        bool: Parol mos kelsa True, aks holda False.
    """
    return password_hash.verify(plain_password, hashed_password)


def create_session_token() -> str:
    """
    Kriptografik jihatdan xavfsiz tasodifiy session token yaratadi.

    Returns:
        str: URL-safe formatdagi tasodifiy session token.
    """
    return secrets.token_urlsafe(32)


def hash_session_token(token: str) -> str:
    """
    Session tokenni SHA-256 algoritmi yordamida hash qilib,
    hexadecimal formatdagi hash qiymatini qaytaradi.

    Args:
        token: Hashlanishi kerak bo'lgan original session token.

    Returns:
        str: 64 belgidan iborat SHA-256 hash qiymati.
    """
    return hashlib.sha256(token.encode()).hexdigest()


def get_session_expiration() -> datetime:
    """
    Session uchun amal qilish muddatini hisoblaydi va
    tugash vaqtini UTC timezone bilan qaytaradi.

    Returns:
        datetime: Session tugashining UTC vaqti.
    """
    return datetime.now(timezone.utc) + timedelta(days=SESSION_EXPIRE_DAYS)
