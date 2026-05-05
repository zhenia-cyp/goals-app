from datetime import timedelta, datetime
import jwt
from core.config import settings
from utils.exceptions import CredentialsException, TokenExpiredException


def get_expiry_time(minutes: int) -> datetime:
    """returns the expiration date"""
    return datetime.utcnow() + timedelta(minutes=minutes)


def create_access_token(data: dict):
    """this function creates a new JWT access token with the provided data"""
    to_encode = data.copy()
    expire = get_expiry_time(settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({'exp': expire})
    return jwt.encode(to_encode, settings.JWT_SECRET_KEY, algorithm=settings.ALGORITHM)


def create_refresh_token(data: dict):
    to_encode = data.copy()
    expire = get_expiry_time(settings.REFRESH_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, settings.JWT_SECRET_KEY, algorithm=settings.ALGORITHM)


def decode_access_token(token: str):
    """Decodes a access token and returns the payload."""
    try:
        payload = jwt.decode(token, settings.JWT_SECRET_KEY, algorithms=[settings.ALGORITHM])
        return payload
    except jwt.ExpiredSignatureError as exc:
        raise TokenExpiredException("Token has expired") from exc
    except jwt.InvalidTokenError as exc:
        raise CredentialsException("Invalid token") from exc


def get_email_from_payload(token: str):
    """returns email from payload"""
    payload = decode_access_token(token)
    exp = payload.get('exp')
    if exp is not None and datetime.utcfromtimestamp(exp) < datetime.utcnow():
        raise TokenExpiredException("Token has expired")
    email = payload.get("sub")
    if email is None:
        raise CredentialsException("Could not validate credentials")
    return email


def decode_refresh_token(token: str):
    """Decodes a JWT refresh token and returns the payload."""
    try:
        payload = jwt.decode(token, settings.JWT_SECRET_KEY, algorithms=[settings.ALGORITHM])
        return payload
    except jwt.ExpiredSignatureError as exc:
        raise TokenExpiredException("Refresh token has expired") from exc
    except jwt.InvalidTokenError as exc:
        raise CredentialsException("Invalid refresh token") from exc


def get_data_from_refresh_token(token: str):
    """check the refresh token"""
    payload = decode_refresh_token(token)
    exp = payload.get('exp')
    if exp is not None and datetime.utcfromtimestamp(exp) < datetime.utcnow():
        raise TokenExpiredException("Refresh token has expired")
    email = payload.get("sub")
    if email is None:
        raise CredentialsException("Refresh token: could not validate credentials")
    return email


def create_reset_password_token(data: dict):
    """this function creates a new reset token"""
    to_encode = data.copy()
    expire = get_expiry_time(settings.RESET_PASSWORD_TOKEN_EXPIRE_MINUTES)
    to_encode.update({'exp': expire})
    return jwt.encode(to_encode, settings.JWT_SECRET_KEY, algorithm=settings.ALGORITHM)


def decode_reset_password_token(token: str):
    """Decodes a JWT reset password token and returns the payload."""
    try:
        payload = jwt.decode(token, settings.JWT_SECRET_KEY, algorithms=[settings.ALGORITHM])
        return payload
    except jwt.ExpiredSignatureError as exc:
        raise TokenExpiredException("Reset password token has expired") from exc
    except jwt.InvalidTokenError as exc:
        raise CredentialsException("Invalid reset password token") from exc


def get_email_from_reset_password_token(token: str):
    """check the reset password token"""
    payload = decode_reset_password_token(token)
    exp = payload.get('exp')
    if exp is not None and datetime.utcfromtimestamp(exp) < datetime.utcnow():
        raise TokenExpiredException("Reset password token has expired")
    email = payload.get("sub")
    if email is None:
        raise CredentialsException("Reset password token: could not validate credentials")
    return email


def create_email_verification_token(data: dict):
    to_encode = data.copy()
    expire = get_expiry_time(settings.EMAIL_VERIFICATION_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, settings.JWT_SECRET_KEY, algorithm=settings.ALGORITHM)


def decode_email_verification_token(token: str):
    """Decodes a JWT  email verification token and returns the payload."""
    try:
        payload = jwt.decode(token, settings.JWT_SECRET_KEY, algorithms=[settings.ALGORITHM])
        return payload
    except jwt.ExpiredSignatureError as exc:
        raise TokenExpiredException("Email verification token has expired") from exc
    except jwt.InvalidTokenError as exc:
        raise CredentialsException("Invalid email verification token") from exc


def get_email_from_verification_token(token: str):
    """check the email_verification token"""
    payload = decode_email_verification_token(token)
    exp = payload.get('exp')
    if exp is not None and datetime.utcfromtimestamp(exp) < datetime.utcnow():
        raise TokenExpiredException("Email verification token has expired expired")
    email = payload.get("sub")
    if email is None:
        raise CredentialsException("Email verification token: could not validate credentials")
    return email





