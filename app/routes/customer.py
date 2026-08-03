
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.db import get_db
from app.dependencies import get_current_user
from app.models import User
from app.schemas.common import MessageResponse
from app.schemas.customer import (
    CustomerCreate,
    CustomerListResponse,
    CustomerMessageResponse,
    CustomerPaginationResponse,
    CustomerResponse,
    CustomerUpdate
)
from app.services.customer_service import (
    create_customer,
    delete_customer,
    get_customer_by_id,
    get_customers,
    update_customer
)
from app.utils.permissions import admin_required, admin_or_loan_officer_required


# router
router = APIRouter(
    prefix="/customers",
    tags=["Customers"]
)


# create customer
@router.post(
    "",
    response_model=CustomerMessageResponse,
    status_code=status.HTTP_201_CREATED
)
def create_customer_route(
    customer_data: CustomerCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    # check admin access
    admin_required(current_user)

    return create_customer(
        customer_data=customer_data,
        current_user=current_user,
        db=db
    )


# get all customers
@router.get(
    "",
    response_model=CustomerPaginationResponse
)
def get_customers_route(
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    # check admin or loan officer access
    admin_or_loan_officer_required(current_user)

    return get_customers(
        page=page,
        limit=limit,
        db=db
    )


# get customer by id
@router.get(
    "/{customer_id}",
    response_model=CustomerMessageResponse
)
def get_customer_by_id_route(
    customer_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    # check admin or loan officer access
    admin_or_loan_officer_required(current_user)

    return get_customer_by_id(
        customer_id=customer_id,
        db=db
    )


# update customer
@router.put(
    "/{customer_id}",
    response_model=CustomerMessageResponse
)
def update_customer_route(
    customer_id: int,
    customer_data: CustomerUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    # check admin access
    admin_required(current_user)

    return update_customer(
        customer_id=customer_id,
        customer_data=customer_data,
        db=db
    )


# delete customer
@router.delete(
    "/{customer_id}",
    response_model=MessageResponse
)
def delete_customer_route(
    customer_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    # check admin access
    admin_required(current_user)

    return delete_customer(
        customer_id=customer_id,
        db=db
    )