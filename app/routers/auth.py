from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Response,
    Request,
    status
)

from sqlalchemy import select, delete
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from ..database.database import get_db
from ..models.user import User
from ..models.session import Session as AuthSession
from ..schemas.user import UserCreate, UserResponse
from ..schemas.auth import LoginRequest, LoginUserResponse, LoginResponse
from ..core.security import (
    hash_password,
    verify_password,
    create_session_token,
    hash_session_token,
    get_session_expiration
)
from ..core.settings import SESSION_EXPIRE_DAYS, COOKIE_SECURE
from ..dependencies.auth import get_current_user


router = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)

# 1. REGISTER
@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
)
async def register(
    user_data: UserCreate,
    db: Session = Depends(get_db)
) -> UserResponse:
    existing_user = db.scalar(
        select(User).where(
            (User.username == user_data.username)
        )
    )

    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Username already exists"
        )

    user = User(
        username=user_data.username,
        password=hash_password(user_data.password)
    )

    db.add(user)

    try:
        db.commit()
        db.refresh(user)

    except IntegrityError:
        db.rollback()

        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Username already exists"
        )

    return user


# 2. LOGIN
@router.post("/login", status_code=status.HTTP_200_OK, response_model=LoginResponse)
async def login(
    response: Response,
    credentials: LoginRequest,
    db: Session = Depends(get_db)
) -> LoginResponse:
    user = db.scalar(
        select(User).where(
            User.username == credentials.username
        )
    )

    if not user or not verify_password(
        credentials.password,
        user.password
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username"
        )

    # Yangi session token
    token = create_session_token()

    # Database'da faqat hash saqlanadi
    token_hash = hash_session_token(token)

    session = AuthSession(
        token=token_hash,
        user_id=user.id,
        expires_at=get_session_expiration()
    )

    db.add(session)
    db.commit()

    # Cookie o'rnatish
    response.set_cookie(
        key="session_id",
        value=token,
        httponly=True,
        secure=COOKIE_SECURE,
        samesite="lax",
        max_age=SESSION_EXPIRE_DAYS * 24 * 60 * 60,
        path="/"
    )

    return LoginResponse(user=LoginUserResponse(id=user.id, username=user.username))


# 3. LOGOUT
@router.post("/logout")
async def logout(
    request: Request,
    response: Response,
    db: Session = Depends(get_db)
) -> dict:
    token = request.cookies.get("session_id")

    if token:
        token_hash = hash_session_token(token)

        session = db.scalar(
            select(AuthSession).where(
                AuthSession.token == token_hash
            )
        )

        if session:
            db.delete(session)
            db.commit()

    response.delete_cookie(
        key="session_id",
        path="/",
        httponly=True,
        secure=COOKIE_SECURE,
        samesite="lax"
    )

    return {
        "message": "Logout successful"
    }


# 4. GET CURRENT USER
@router.get(
    "/me",
    status_code=status.HTTP_200_OK,
    response_model=UserResponse
)
async def get_me(
    current_user: User = Depends(get_current_user)
) -> UserResponse:
    return current_user


# 5. LOGOUT ALL SESSIONS
@router.post("/logout-all")
async def logout_all(
    response: Response,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
) -> dict:
    db.execute(
        delete(AuthSession).where(
            AuthSession.user_id == current_user.id
        )
    )

    db.commit()

    response.delete_cookie(
        key="session_id",
        path="/",
        httponly=True,
        secure=COOKIE_SECURE,
        samesite="lax"
    )

    return {
        "message": "All sessions revoked"
    }
