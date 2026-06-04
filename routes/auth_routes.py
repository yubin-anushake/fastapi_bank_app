from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from db.database import get_db
import os
from jose import jwt
from fastapi.security import OAuth2PasswordRequestForm
from schemas.user_schema import UserCreate, TokenResponse, UserResponse, RefreshTokenRequest
from services.auth_services import create_user, login_user, refresh_access_token
from services.token_blacklist import blacklist_token
from services.auth_services import oauth2_scheme
from schemas.common_schema import StandardResponse
from datetime import datetime, UTC
from exceptions.custom_exceptions import (
    BadRequestException
)

router = APIRouter(prefix="/auth", tags=["Auth"])


@router.post("/register", status_code=201, response_model=StandardResponse)
def register(data: UserCreate, db: Session = Depends(get_db)):

    user = create_user(db, data.name, data.email, data.password, data.role)

    return StandardResponse(
        success = True,
        data = UserResponse.model_validate(user),
        message = f"User created, user id: {user.id}"
    )


@router.post("/login", response_model=TokenResponse)
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    
    access_token = login_user(db, form_data.username, form_data.password)

    if not access_token:
        raise BadRequestException("User not logged in")

    return TokenResponse(
        access_token = access_token["access_token"],
        refresh_token = access_token["refresh_token"],
        token_type = "bearer"
    )


@router.post("/refresh", response_model=TokenResponse)
def refresh_token(data: RefreshTokenRequest, db: Session = Depends(get_db)):

    new_access_token = refresh_access_token(db, data.refresh_token)

    return TokenResponse(
        access_token = new_access_token,
        refresh_token = data.refresh_token,
        token_type = "bearer"
    )


@router.post("/logout")
def logout(token: str = Depends(oauth2_scheme)):

    payload = jwt.decode(token, os.get("SECRET_KEY"), algorithms=[os.get("ALGORITHM")])
    
    exp_timestamp = payload.get("exp")

    if not exp_timestamp:
        raise BadRequestException("Invalid token")
    
    exp_datetime = datetime.fromtimestamp(exp_timestamp, UTC)

    remaining_seconds = int(
        (exp_datetime - datetime.now(UTC)).total_seconds()
    )

    if remaining_seconds > 0:
        blacklist_token(token, remaining_seconds)

    return StandardResponse(
        success=True,
        message="Logged out"
    )