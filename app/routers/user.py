from fastapi import APIRouter, Depends, status

from ..dependencies.auth import get_current_user
from ..models.user import User
from ..schemas.user import UserResponse


router = APIRouter(
    prefix="/users",
    tags=["Users"]
)


# 6. PROFILE
@router.get(
    "/profile",
    status_code=status.HTTP_200_OK,
    response_model=UserResponse,
)
async def get_profile(
    current_user: User = Depends(get_current_user)
) -> UserResponse:
    return current_user
