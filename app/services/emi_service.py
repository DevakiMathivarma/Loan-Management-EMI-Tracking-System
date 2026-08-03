

import logging
import math
from datetime import date, timedelta

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models import Customer, EMI, Loan, PaymentStatus, User, UserRole


# logger
logger = logging.getLogger(__name__)


# generate emi schedule
def generate_emi_schedule(
    loan: Loan,
    db: Session
):

    try:

        # check existing emis
        existing_emi = db.query(EMI).filter(EMI.loan_id == loan.id).first()

        if existing_emi:

            logger.warning("EMI schedule already exists.")

            return

        # calculate emi amount
        emi_amount = round(loan.loan_amount / loan.tenure_months, 2)

        # generate emis
        for emi_number in range(1, loan.tenure_months + 1):

            emi = EMI(
                loan_id=loan.id,
                emi_number=emi_number,
                due_date=loan.approved_date + timedelta(days=30 * emi_number),
                amount=emi_amount,
                payment_status=PaymentStatus.PENDING
            )

            db.add(emi)

        # save changes
        db.commit()

        logger.info("EMI schedule generated successfully.")

    except Exception as e:

        db.rollback()

        logger.error(f"Error generating EMI schedule : {e}")

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to generate EMI schedule."
        )


# get all emis
def get_emis(
    page: int,
    limit: int,
    current_user: User,
    db: Session
):

    try:

        # get emi query
        query = db.query(EMI)

        # customer can view only own emis
        if current_user.role == UserRole.CUSTOMER:

            customer = db.query(Customer).filter(Customer.user_id == current_user.id).first()

            if not customer:

                logger.warning("Customer not found.")

                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Customer not found."
                )

            query = query.join(Loan).filter(
                Loan.customer_id == customer.id
            )

        # update overdue status
        emis = query.all()

        for emi in emis:

            if emi.payment_status == PaymentStatus.PENDING:

                if emi.due_date < date.today():

                    emi.payment_status = PaymentStatus.OVERDUE

        # save overdue updates
        db.commit()

        # count emis
        total_records = query.count()

        # calculate pages
        total_pages = math.ceil(total_records / limit) if total_records > 0 else 1

        # get paginated emis
        emis = query.offset((page - 1) * limit).limit(limit).all()

        logger.info("EMIs fetched successfully.")

        return {
            "message": "EMIs fetched successfully.",
            "total_records": total_records,
            "total_pages": total_pages,
            "current_page": page,
            "page_size": limit,
            "data": emis
        }

    except HTTPException:

        raise

    except Exception as e:

        db.rollback()

        logger.error(f"Error fetching EMIs : {e}")

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to fetch EMIs."
        )

from datetime import date

from app.models import Customer, LoanStatus


# get loan emis
def get_loan_emis(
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

        # customer can view only own loan emis
        if current_user.role == UserRole.CUSTOMER:

            customer = db.query(Customer).filter(Customer.user_id == current_user.id).first()

            if not customer:

                logger.warning("Customer not found.")

                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Customer not found."
                )

            if loan.customer_id != customer.id:

                logger.warning("You are not authorized to view these EMIs.")

                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="You are not authorized to view these EMIs."
                )

        # get emis
        emis = db.query(EMI).filter(EMI.loan_id == loan_id).all()

        # update overdue emis
        for emi in emis:

            if emi.payment_status == PaymentStatus.PENDING:

                if emi.due_date < date.today():

                    emi.payment_status = PaymentStatus.OVERDUE

        # save overdue updates
        db.commit()

        logger.info("Loan EMIs fetched successfully.")

        return {
            "message": "Loan EMIs fetched successfully.",
            "data": emis
        }

    except HTTPException:

        raise

    except Exception as e:

        db.rollback()

        logger.error(f"Error fetching loan EMIs : {e}")

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to fetch loan EMIs."
        )


# pay emi
def pay_emi(
    emi_id: int,
    current_user: User,
    db: Session
):

    try:

        # get emi
        emi = db.query(EMI).filter(EMI.id == emi_id).first()

        if not emi:

            logger.warning("EMI not found.")

            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="EMI not found."
            )

        # get loan
        loan = db.query(Loan).filter(Loan.id == emi.loan_id).first()

        # get customer
        customer = db.query(Customer).filter(Customer.user_id == current_user.id).first()

        if not customer:

            logger.warning("Customer not found.")

            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Customer not found."
            )

        # check ownership
        if loan.customer_id != customer.id:

            logger.warning("You are not authorized to pay this EMI.")

            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You are not authorized to pay this EMI."
            )

        # check payment
        if emi.payment_status == PaymentStatus.PAID:

            logger.warning("EMI already paid.")

            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="EMI already paid."
            )

        # mark paid
        emi.payment_status = PaymentStatus.PAID

        emi.payment_date = date.today()

        # save payment
        db.commit()

        db.refresh(emi)

        # check remaining emis
        pending_emi = db.query(EMI).filter(
            EMI.loan_id == loan.id,
            EMI.payment_status != PaymentStatus.PAID
        ).first()

        # close loan
        if not pending_emi:

            loan.approval_status = LoanStatus.CLOSED

            loan.closed_date = date.today()

            db.commit()

            db.refresh(loan)

        logger.info("EMI paid successfully.")

        return {
            "message": "EMI paid successfully.",
            "data": emi
        }

    except HTTPException:

        raise

    except Exception as e:

        db.rollback()

        logger.error(f"Error paying EMI : {e}")

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to pay EMI."
        )