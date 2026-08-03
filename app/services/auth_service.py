# app/services/auth_service.py

import logging

from fastapi import HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from app.models import User, UserRole
from app.schemas.common import TokenResponse
from app.schemas.user import UserCreate
from app.utils.auth import (
    create_access_token,
    hash_password,
    verify_password
)

# logger
logger = logging.getLogger(__name__)


# register loan officer
def register_loan_officer(
    user_data: UserCreate,
    db: Session
):

    try:

        # check email
        existing_user = db.query(User).filter(User.email == user_data.email).first()

        if existing_user:

            logger.warning("Email already exists.")

            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already exists."
            )

        # create loan officer
        user = User(
            name=user_data.name,
            email=user_data.email,
            password=hash_password(user_data.password),
            role=UserRole.LOAN_OFFICER,
            is_active=True
        )

        # save user
        db.add(user)

        db.commit()

        db.refresh(user)

        logger.info("Loan officer created successfully.")

        return {
            "message": "Loan officer created successfully.",
            "data": user
        }

    except HTTPException:

        raise

    except Exception as e:

        logger.error(f"Error creating loan officer : {e}")

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create loan officer."
        )


# login
def login(
    login_data: OAuth2PasswordRequestForm,
    db: Session
):

    try:

        # check email
        user = db.query(User).filter(User.email == login_data.username).first()

        if not user:

            logger.warning("Invalid email.")

            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid email or password."
            )

        # verify password
        if not verify_password(login_data.password, user.password):

            logger.warning("Invalid password.")

            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid email or password."
            )

        # check active user
        if not user.is_active:

            logger.warning("Inactive user.")

            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="User account is inactive."
            )

        # generate token
        access_token = create_access_token(
            {
                "sub": user.email,
                "role": user.role.value
            }
        )

        logger.info("Login successful.")

        return TokenResponse(
            access_token=access_token,
            token_type="bearer"
        )

    except HTTPException:

        raise

    except Exception as e:

        logger.error(f"Login failed : {e}")

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Login failed."
        )