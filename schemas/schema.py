from pydantic import BaseModel, ConfigDict, EmailStr
from datetime import datetime


class RegisterUserSchema(BaseModel):
    username: str
    email: EmailStr | str
    firstname: str
    lastname: str
    password: str
    google_access_token: str | None = None
    google_refresh_token: str | None = None
    is_active: bool

    model_config = ConfigDict(from_attributes=True)


class UserResponse(BaseModel):
    id: int
    username: str
    email: str
    is_active: bool
    created_at: str | datetime

    model_config = ConfigDict(from_attributes=True)

    @classmethod
    def local_time(cls, user):
        return cls(
            id=user.id,
            username=user.username,
            email=user.email,
            is_active=user.is_active,
            created_at=user.local_date().strftime('%Y-%m-%d, %H:%M')
        )


class UserSignInRequest(BaseModel):
        email: str
        password: str

        model_config = ConfigDict(from_attributes=True)


class ProfileResponse(BaseModel):
    id: int
    username: str
    firstname: str
    lastname: str
    email: str
    created_at: str

    model_config = ConfigDict(from_attributes=True)

    @classmethod
    def local_time(cls, user):
        return cls(
            id=user.id,
            username=user.username,
            firstname=user.firstname,
            lastname=user.lastname,
            email=user.email,
            created_at=user.local_date().strftime('%Y-%m-%d, %H:%M')
        )


class EmailSchema(BaseModel):
    to_email: str
    subject: str
    body: str


class ResetPasswordRequest(BaseModel):
    email: str


class ResetPasswordConfirm(BaseModel):
    token: str
    new_password: str


class ChangePassword(BaseModel):
    old_password: str
    new_password: str


class ChangeEmail(BaseModel):
    new_email: EmailStr


class VerifyEmail(BaseModel):
    token: str
