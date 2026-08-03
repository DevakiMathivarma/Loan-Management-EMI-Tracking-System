# app/routes/loan.py

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.db import get_db
from app.dependencies import get_current_user
from app.models import User
from app.schemas.emi import EMIListResponse
from app.schemas.loan import (
    LoanCreate,
    LoanMessageResponse,
    LoanPaginationResponse,
    LoanUpdate
)
from app.services.emi_service import get_loan_emis
from app.services.loan_service import (
    create_loan,
    get_loan_by_id,
    get_loans,
    update_loan
)
from app.utils.permissions import customer_required, admin_or_loan_officer_required, loan_officer_required


# router
router = APIRouter(
    prefix="/loans",
    tags=["Loan Management"]
)


# create loan
@router.post(
    "",
    response_model=LoanMessageResponse,
    status_code=status.HTTP_201_CREATED
)
def create_loan_route(
    loan_data: LoanCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    # check customer access
    customer_required(current_user)

    return create_loan(
        loan_data=loan_data,
        current_user=current_user,
        db=db
    )


# get all loans
@router.get(
    "",
    response_model=LoanPaginationResponse
)
def get_loans_route(
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    return get_loans(
        page=page,
        limit=limit,
        current_user=current_user,
        db=db
    )


# get loan by id
@router.get(
    "/{loan_id}",
    response_model=LoanMessageResponse
)
def get_loan_by_id_route(
    loan_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    return get_loan_by_id(
        loan_id=loan_id,
        current_user=current_user,
        db=db
    )


# approve or reject loan
@router.put(
    "/{loan_id}",
    response_model=LoanMessageResponse
)
def update_loan_route(
    loan_id: int,
    loan_data: LoanUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    # check loan officer access
    loan_officer_required(current_user)

    return update_loan(
        loan_id=loan_id,
        loan_data=loan_data,
        current_user=current_user,
        db=db
    )


# get loan emis
@router.get(
    "/{loan_id}/emis",
    response_model=EMIListResponse
)
def get_loan_emis_route(
    loan_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    return get_loan_emis(
        loan_id=loan_id,
        current_user=current_user,
        db=db
    )