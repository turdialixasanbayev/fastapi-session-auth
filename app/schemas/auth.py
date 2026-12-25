from pydantic import BaseModel


class LoginRequest(BaseModel):
    username: str
    password: str


class LoginUserResponse(BaseModel):
    id: int
    username: str


class LoginResponse(BaseModel):
    message: str = "Login successful"
    user: LoginUserResponse
