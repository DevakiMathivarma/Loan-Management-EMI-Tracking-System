# app/schemas/emi.py

from datetime import date, datetime

from pydantic import BaseModel, ConfigDict

from app.models import PaymentStatus
from app.schemas.loan import LoanNested


# common emi fields
class EMIBase(BaseModel):
    emi_number: int
    due_date: date
    amount: float


# create emi
class EMICreate(EMIBase):
    loan_id: int


# pay emi
class EMIPayment(BaseModel):
    pass


# emi response
class EMIResponse(EMIBase):
    id: int
    payment_status: PaymentStatus
    payment_date: date | None
    loan: LoanNested
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


# message response
class EMIMessageResponse(BaseModel):
    message: str
    data: EMIResponse


# list response
class EMIListResponse(BaseModel):
    message: str
    data: list[EMIResponse]


# pagination response
class EMIPaginationResponse(BaseModel):
    message: str
    total_records: int
    total_pages: int
    current_page: int
    page_size: int
    data: list[EMIResponse]