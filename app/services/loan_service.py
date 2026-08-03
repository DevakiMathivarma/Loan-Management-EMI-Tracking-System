

import logging
import math

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models import Customer, Loan, LoanStatus, User, UserRole
from app.schemas.loan import LoanCreate


# logger
logger = logging.getLogger(__name__)


# create loan
def create_loan(
    loan_data: LoanCreate,
    current_user: User,
    db: Session
):

    try:

        # check customer
        customer = db.query(Customer).filter(Customer.user_id == current_user.id).first()

        if not customer:

            logger.warning("Customer not found.")

            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Customer not found."
            )

        # create loan
        loan = Loan(
            customer_id=customer.id,
            loan_type=loan_data.loan_type,
            loan_amount=loan_data.loan_amount,
            interest_rate=loan_data.interest_rate,
            tenure_months=loan_data.tenure_months,
            approval_status=LoanStatus.PENDING
        )

        # save loan
        db.add(loan)

        db.commit()

        db.refresh(loan)

        logger.info("Loan application submitted successfully.")

        return {
            "message": "Loan application submitted successfully.",
            "data": loan
        }

    except HTTPException:

        raise

    except Exception as e:

        db.rollback()

        logger.error(f"Error creating loan : {e}")

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to submit loan application."
        )


# get all loans
def get_loans(
    page: int,
    limit: int,
    current_user: User,
    db: Session
):

    try:

        # get loan query
        query = db.query(Loan)

        # customer can view only own loans
        if current_user.role == UserRole.CUSTOMER:

            customer = db.query(Customer).filter(Customer.user_id == current_user.id).first()

            if not customer:

                logger.warning("Customer not found.")

                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Customer not found."
                )

            query = query.filter(Loan.customer_id == customer.id)

        # count loans
        total_records = query.count()

        # calculate total pages
        total_pages = math.ceil(total_records / limit) if total_records > 0 else 1

        # get loans
        loans = query.offset((page - 1) * limit).limit(limit).all()

        logger.info("Loans fetched successfully.")

        return {
            "message": "Loans fetched successfully.",
            "total_records": total_records,
            "total_pages": total_pages,
            "current_page": page,
            "page_size": limit,
            "data": loans
        }

    except HTTPException:

        raise

    except Exception as e:

        logger.error(f"Error fetching loans : {e}")

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to fetch loans."
        )

from datetime import date

from app.schemas.loan import LoanUpdate
from app.services.emi_service import generate_emi_schedule


# get loan by id
def get_loan_by_id(
    loan_id: int,
    current_user: User,
    db: Session
):

    try:

        # get loan
        loan = db.query(Loan).filter(Loan.id == loan_id).first()

        if not loan:

            logger.warning("Loan not found.")

            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Loan not found."
            )

        # customer can view only own loan
        if current_user.role == UserRole.CUSTOMER:

            customer = db.query(Customer).filter(Customer.user_id == current_user.id).first()

            if not customer:

                logger.warning("Customer not found.")

                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Customer not found."
                )

            if loan.customer_id != customer.id:

                logger.warning("You are not authorized to view this loan.")

                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="You are not authorized to view this loan."
                )

        logger.info("Loan fetched successfully.")

        return {
            "message": "Loan fetched successfully.",
            "data": loan
        }

    except HTTPException:

        raise

    except Exception as e:

        logger.error(f"Error fetching loan : {e}")

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to fetch loan."
        )


# update loan
def update_loan(
    loan_id: int,
    loan_data: LoanUpdate,
    current_user: User,
    db: Session
):

    try:

        # get loan
        loan = db.query(Loan).filter(Loan.id == loan_id).first()

        if not loan:

            logger.warning("Loan not found.")

            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Loan not found."
            )

        # check loan status
        if loan.approval_status != LoanStatus.PENDING:

            logger.warning("Loan already processed.")

            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Loan already processed."
            )

        # get customer
        customer = db.query(Customer).filter(Customer.id == loan.customer_id).first()

        if not customer:

            logger.warning("Customer not found.")

            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Customer not found."
            )

        # get updated fields
        update_data = loan_data.model_dump(exclude_unset=True)

        # validate approval
        if update_data.get("approval_status") == LoanStatus.APPROVED:

            if customer.credit_score < 650:

                logger.warning("Customer is not eligible for loan approval.")

                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Customer is not eligible for loan approval."
                )

            loan.approved_by = current_user.id

            loan.approved_date = date.today()

        # validate rejection
        if update_data.get("approval_status") == LoanStatus.REJECTED:

            loan.approved_by = current_user.id

        # update loan
        for field, value in update_data.items():

            setattr(loan, field, value)

        # save changes
        db.commit()

        db.refresh(loan)

        # generate emi schedule
        if loan.approval_status == LoanStatus.APPROVED:

            generate_emi_schedule(
                loan=loan,
                db=db
            )

            db.refresh(loan)

        logger.info("Loan updated successfully.")

        return {
            "message": "Loan updated successfully.",
            "data": loan
        }

    except HTTPException:

        raise

    except Exception as e:

        db.rollback()

        logger.error(f"Error updating loan : {e}")

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update loan."
        )