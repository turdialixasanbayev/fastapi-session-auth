from datetime import datetime, timezone

from fastapi import Depends, HTTPException, Request, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..database.database import get_db
from ..models.user import User
from ..models.session import Session as AuthSession
from ..core.security import hash_session_token


def get_current_user(request: Request, db: Session = Depends(get_db)) -> User:
    token = request.cookies.get("session_id")  # token ni cookie dan qidiryapti

    if not token:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Authentication required")  # token bolmasa error

    token_hash = hash_session_token(token)  # token hash

    session = db.scalar(
        select(AuthSession).where(
            AuthSession.token == token_hash
        )
    )  # session qidirilyapti

    if session is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid session"
        )  # session bolmasa error

    expires_at = session.expires_at

    if expires_at.tzinfo is None:
        expires_at = expires_at.replace(tzinfo=timezone.utc)

    if expires_at <= datetime.now(timezone.utc):
        db.delete(session)
        db.commit()

        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Session expired"
        )  # session expired bolsa error

    user = db.get(User, session.user_id)  # session.user_id boyicha user olindi

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found"
        )  # user yoq bolsa error

    return user
