from fastapi import Depends
import os
from fastapi.security import OAuth2PasswordBearer
from passlib.context import CryptContext
from jose import jwt, JWTError
from jose.exceptions import ExpiredSignatureError
from datetime import datetime, UTC, timedelta
from sqlalchemy.orm import Session
from model.user_model import User
import time
from model.account_model import Account
from db.database import get_db
from services.token_blacklist import is_blacklisted
from exceptions.custom_exceptions import (
    NotFoundException,
    BadRequestException,
    ForbiddenException,
    UnauthorizedException
)

SECRET_KEY = os.getenv("SECRET_KEY")
ALGORITHM = os.getenv("ALGORITHM")

pwd_context = CryptContext(schemes=["bcrypt"], deprecated ="auto")

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/login")

def hash_password(password: str):

    return pwd_context.hash(password)

def verify_password(password: str, hashed: str):
    
    return pwd_context.verify(password, hashed)

def email_validate(db: Session, email: str):
    
    return db.query(User).filter(User.email == email).first()

def create_access_token(user_id: int):

    payload = {
        "sub": str(user_id),
        "type": "access",
        "exp": datetime.now(UTC) + timedelta(hours=1)
    }

    return jwt.encode(
        payload, 
        SECRET_KEY, 
        algorithm=ALGORITHM
    )

def create_refresh_token(user_id: int):

    payload = {
        "sub": str(user_id),
        "type": "refresh",
        "exp": datetime.now(UTC) + timedelta(days=7)
    }

    return jwt.encode(
        payload,
        SECRET_KEY,
        algorithm=ALGORITHM
    )

def create_user(db: Session, name: str, email: str, password: str, role: str):

    result = email_validate(db, email)

    if result:
        raise BadRequestException("Email already registered")
    
    if not name:
        raise BadRequestException("Name is required")
    
    hashed_password = hash_password(password)
    user = User(
        name=name,
        email=email,
        role=role,
        password_hash = hashed_password
    )
    
    db.add(user)
    db.commit()
    db.refresh(user)

    return user

def login_user(db: Session, email: str, password: str):

    user = email_validate(db, email)

    if not user:
        raise NotFoundException("Email not found")
    
    is_valid = verify_password(password, user.password_hash)

    if not is_valid:
        raise UnauthorizedException("Invalid credentials")
    
    access_token = create_access_token(user.id)
    refresh_token = create_refresh_token(user.id)

    return {
        "access_token": access_token,
        "refresh_token": refresh_token
    }

def get_users(db: Session):

    return db.query(User).all()
    
def get_accounts(db: Session):

    return db.query(Account).all()

def get_current_user(db: Session = Depends(get_db), token: str = Depends(oauth2_scheme)):

    if is_blacklisted(token):
        raise UnauthorizedException("Token revoked")

    try:

        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])

        if payload.get("type") != "access":
            raise ForbiddenException("Invalid token type")
        
        sub = payload.get("sub")

        if sub is None:
            raise ForbiddenException("Invalid token")

        user_id  = int(sub)

        user = db.query(User).filter(User.id == user_id).first()

        if not user :
            raise NotFoundException("User not found")
        
        if not user.is_active:
            raise ForbiddenException("Inactive user")

        return user
    
    except ExpiredSignatureError:

        raise ForbiddenException("Token expired")
    
    except JWTError:

        raise ForbiddenException("Invalid token")
    
def refresh_access_token(db: Session, refresh_token: str):

    try:

        payload = jwt.decode(
            refresh_token,
            SECRET_KEY,
            algorithms=[ALGORITHM]
        )

        if payload.get("type") != "refresh":
            raise ForbiddenException("Invalid token type")

        sub = payload.get("sub")
        
        if sub is None:
            raise ForbiddenException("Invalid token")

        user_id = int(sub)

        user = db.query(User).filter(User.id == user_id).first()

        if not user:
            raise NotFoundException("User not found")
        
        if not user.is_active:
            raise ForbiddenException("Inactive user")

        return create_access_token(user_id)

    except ExpiredSignatureError:
        raise ForbiddenException("Refresh token expired")

    except JWTError:
        raise ForbiddenException("Invalid refresh token")
    
def require_role(allowed_roles: list[str]):

    def role_checker(current_user: User = Depends(get_current_user)):

        if current_user.role not in allowed_roles:

            raise ForbiddenException(
                "Access denied"
            )

        return current_user

    return role_checker