# app/routes/auth.py

from fastapi import APIRouter, Depends, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from app.db import get_db
from app.dependencies import get_current_user
from app.models import User
from app.schemas.common import TokenResponse
from app.schemas.user import UserCreate, UserMessageResponse
from app.services.auth_service import login, register_loan_officer
from app.utils.permissions import admin_required


# router
router = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)


# register loan officer
@router.post(
    "/register",
    response_model=UserMessageResponse,
    status_code=status.HTTP_201_CREATED
)
def register(
    user_data: UserCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    # check admin access
    admin_required(current_user)

    return register_loan_officer(
        user_data=user_data,
        db=db
    )


# login
@router.post(
    "/login",
    response_model=TokenResponse
)
def login_user(
    login_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
):

    return login(
        login_data=login_data,
        db=db
    )