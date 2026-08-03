

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.db import get_db
from app.dependencies import get_current_user
from app.models import PaymentStatus, User
from app.schemas.report import (
    DashboardMessageResponse,
    EMIReportPaginationResponse,
    LoanReportPaginationResponse
)
from app.services.report_service import (
    dashboard_report,
    filter_emis,
    overdue_emi_report,
    search_loans
)
from app.utils.permissions import admin_or_loan_officer_required


# router
router = APIRouter(
    prefix="/reports",
    tags=["Reports"]
)


# search loans
@router.get(
    "/loans",
    response_model=LoanReportPaginationResponse
)
def search_loans_route(
    customer_name: str | None = Query(None),
    loan_type: str | None = Query(None),
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    # check access
    admin_or_loan_officer_required(current_user)

    return search_loans(
        customer_name=customer_name,
        loan_type=loan_type,
        page=page,
        limit=limit,
        db=db
    )


# filter emis
@router.get(
    "/emis",
    response_model=EMIReportPaginationResponse
)
def filter_emis_route(
    payment_status: PaymentStatus | None = Query(None),
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    # check access
    admin_or_loan_officer_required(current_user)

    return filter_emis(
        payment_status=payment_status,
        page=page,
        limit=limit,
        db=db
    )


# overdue emi report
@router.get(
    "/overdue-emis",
    response_model=EMIReportPaginationResponse
)
def overdue_emi_report_route(
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    # check access
    admin_or_loan_officer_required(current_user)

    return overdue_emi_report(
        page=page,
        limit=limit,
        db=db
    )


# dashboard report
@router.get(
    "/dashboard",
    response_model=DashboardMessageResponse
)
def dashboard_report_route(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    # check access
    admin_or_loan_officer_required(current_user)

    return dashboard_report(
        db=db
    )