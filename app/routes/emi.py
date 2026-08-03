# app/routes/emi.py

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.db import get_db
from app.dependencies import get_current_user
from app.models import User
from app.schemas.emi import (
    EMIListResponse,
    EMIMessageResponse,
    EMIPaginationResponse
)
from app.services.emi_service import (
    get_emis,
    get_loan_emis,
    pay_emi
)
from app.utils.permissions import customer_required


# router
router = APIRouter(
    prefix="/emis",
    tags=["EMI Management"]
)


# get all emis
@router.get(
    "",
    response_model=EMIPaginationResponse
)
def get_all_emis(
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    return get_emis(
        page=page,
        limit=limit,
        current_user=current_user,
        db=db
    )



# pay emi
@router.put(
    "/{emi_id}/pay",
    response_model=EMIMessageResponse
)
def pay_emi_route(
    emi_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    # check customer access
    customer_required(current_user)

    return pay_emi(
        emi_id=emi_id,
        current_user=current_user,
        db=db
    )