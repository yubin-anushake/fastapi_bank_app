from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from db.database import get_db
from fastapi.security import OAuth2PasswordRequestForm
from schemas.user_schema import UserCreate, TokenResponse, UserResponse, RefreshTokenRequest
from model.user_model import User
from services.auth_services import create_user, login_user, refresh_access_token, require_role
from schemas.common_schema import StandardResponse
from exceptions.custom_exceptions import (
    BadRequestException
)

router = APIRouter(prefix="/auth", tags=["Auth"])


@router.post("/register", status_code=201, response_model=StandardResponse)
def register(data: UserCreate, db: Session = Depends(get_db)):

    user = create_user(db, data.email, data.password)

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