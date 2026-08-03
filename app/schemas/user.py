# app/schemas/user.py

from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr

from app.models import UserRole


# common user fields
class UserBase(BaseModel):
    name: str
    email: EmailStr
    role: UserRole


# create loan officer
class UserCreate(UserBase):
    password: str


# nested user response
class UserNested(BaseModel):
    id: int
    name: str
    email: EmailStr
    role: UserRole

    model_config = ConfigDict(from_attributes=True)


# user response
class UserResponse(UserNested):
    is_active: bool
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


# message response
class UserMessageResponse(BaseModel):
    message: str
    data: UserResponse


# list response
class UserListResponse(BaseModel):
    message: str
    data: list[UserResponse]