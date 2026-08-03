

from pydantic import BaseModel

from app.schemas.emi import EMIResponse
from app.schemas.loan import LoanResponse


# dashboard response
class DashboardResponse(BaseModel):
    total_customers: int
    total_loans: int
    pending_loans: int
    approved_loans: int
    rejected_loans: int
    closed_loans: int
    total_emis: int
    paid_emis: int
    pending_emis: int
    overdue_emis: int


# loan report response
class LoanReportPaginationResponse(BaseModel):
    message: str
    total_records: int
    total_pages: int
    current_page: int
    page_size: int
    data: list[LoanResponse]


# emi report response
class EMIReportPaginationResponse(BaseModel):
    message: str
    total_records: int
    total_pages: int
    current_page: int
    page_size: int
    data: list[EMIResponse]


# dashboard message response
class DashboardMessageResponse(BaseModel):
    message: str
    data: DashboardResponse