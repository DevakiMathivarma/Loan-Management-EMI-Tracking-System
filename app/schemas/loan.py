# app/schemas/loan.py

from datetime import date, datetime

from pydantic import BaseModel, ConfigDict

from app.models import LoanStatus
from app.schemas.customer import CustomerResponse


# common loan fields
class LoanBase(BaseModel):
    loan_type: str
    loan_amount: float
    interest_rate: float
    tenure_months: int


# create loan
class LoanCreate(LoanBase):
    pass


# update loan
class LoanUpdate(BaseModel):
    approval_status: LoanStatus


# nested loan response
class LoanNested(BaseModel):
    id: int
    loan_type: str
    loan_amount: float
    interest_rate: float
    tenure_months: int
    approval_status: LoanStatus

    model_config = ConfigDict(from_attributes=True)


# loan response
class LoanResponse(LoanNested):
    approved_date: date | None
    closed_date: date | None
    customer: CustomerResponse
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


# message response
class LoanMessageResponse(BaseModel):
    message: str
    data: LoanResponse


# list response
class LoanListResponse(BaseModel):
    message: str
    data: list[LoanResponse]


# pagination response
class LoanPaginationResponse(BaseModel):
    message: str
    total_records: int
    total_pages: int
    current_page: int
    page_size: int
    data: list[LoanResponse]