# app/schemas/customer.py

from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr

from app.schemas.user import UserNested


# common customer fields
class CustomerBase(BaseModel):
    phone: str
    address: str
    credit_score: int


# create customer
class CustomerCreate(CustomerBase):
    name: str
    email: EmailStr
    password: str


# update customer
class CustomerUpdate(BaseModel):
    phone: str | None = None
    address: str | None = None
    credit_score: int | None = None


# customer response
class CustomerResponse(CustomerBase):
    id: int
    user: UserNested
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


# message response
class CustomerMessageResponse(BaseModel):
    message: str
    data: CustomerResponse


# list response
class CustomerListResponse(BaseModel):
    message: str
    data: list[CustomerResponse]


# pagination response
class CustomerPaginationResponse(BaseModel):
    message: str
    total_records: int
    total_pages: int
    current_page: int
    page_size: int
    data: list[CustomerResponse]