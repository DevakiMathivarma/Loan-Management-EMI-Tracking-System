# app/services/report_service.py

import logging
import math

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models import Customer, EMI, Loan, PaymentStatus


# logger
logger = logging.getLogger(__name__)


# search loans
def search_loans(
    customer_name: str | None,
    loan_type: str | None,
    page: int,
    limit: int,
    db: Session
):

    try:

        # get query
        query = db.query(Loan).join(Customer).join(Customer.user)

        # filter by customer name
        if customer_name:

            query = query.filter(
                Customer.user.has(
                    name=customer_name
                )
            )

        # filter by loan type
        if loan_type:

            query = query.filter(
                Loan.loan_type.ilike(f"%{loan_type}%")
            )

        # count records
        total_records = query.count()

        # calculate pages
        total_pages = math.ceil(total_records / limit) if total_records > 0 else 1

        # get loans
        loans = query.offset(
            (page - 1) * limit
        ).limit(
            limit
        ).all()

        logger.info("Loan report fetched successfully.")

        return {
            "message": "Loan report fetched successfully.",
            "total_records": total_records,
            "total_pages": total_pages,
            "current_page": page,
            "page_size": limit,
            "data": loans
        }

    except HTTPException:

        raise

    except Exception as e:

        logger.error(f"Error fetching loan report : {e}")

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to fetch loan report."
        )


# filter emis
def filter_emis(
    payment_status: PaymentStatus | None,
    page: int,
    limit: int,
    db: Session
):

    try:

        # get query
        query = db.query(EMI)

        # filter payment status
        if payment_status:

            query = query.filter(
                EMI.payment_status == payment_status
            )

        # count records
        total_records = query.count()

        # calculate pages
        total_pages = math.ceil(total_records / limit) if total_records > 0 else 1

        # get emis
        emis = query.offset(
            (page - 1) * limit
        ).limit(
            limit
        ).all()

        logger.info("EMI report fetched successfully.")

        return {
            "message": "EMI report fetched successfully.",
            "total_records": total_records,
            "total_pages": total_pages,
            "current_page": page,
            "page_size": limit,
            "data": emis
        }

    except HTTPException:

        raise

    except Exception as e:

        logger.error(f"Error fetching EMI report : {e}")

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to fetch EMI report."
        )

from sqlalchemy import func

from app.models import LoanStatus


# overdue emi report
def overdue_emi_report(
    page: int,
    limit: int,
    db: Session
):

    try:

        # get overdue emi query
        query = db.query(EMI).filter(
            EMI.payment_status == PaymentStatus.OVERDUE
        )

        # count records
        total_records = query.count()

        # calculate pages
        total_pages = math.ceil(total_records / limit) if total_records > 0 else 1

        # get overdue emis
        emis = query.offset(
            (page - 1) * limit
        ).limit(
            limit
        ).all()

        logger.info("Overdue EMI report fetched successfully.")

        return {
            "message": "Overdue EMI report fetched successfully.",
            "total_records": total_records,
            "total_pages": total_pages,
            "current_page": page,
            "page_size": limit,
            "data": emis
        }

    except HTTPException:

        raise

    except Exception as e:

        logger.error(f"Error fetching overdue EMI report : {e}")

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to fetch overdue EMI report."
        )


# dashboard report
def dashboard_report(
    db: Session
):

    try:

        # total customers
        total_customers = db.query(Customer).count()

        # total loans
        total_loans = db.query(Loan).count()

        # pending loans
        pending_loans = db.query(Loan).filter(
            Loan.approval_status == LoanStatus.PENDING
        ).count()

        # approved loans
        approved_loans = db.query(Loan).filter(
            Loan.approval_status == LoanStatus.APPROVED
        ).count()

        # rejected loans
        rejected_loans = db.query(Loan).filter(
            Loan.approval_status == LoanStatus.REJECTED
        ).count()

        # closed loans
        closed_loans = db.query(Loan).filter(
            Loan.approval_status == LoanStatus.CLOSED
        ).count()

        # total emis
        total_emis = db.query(EMI).count()

        # paid emis
        paid_emis = db.query(EMI).filter(
            EMI.payment_status == PaymentStatus.PAID
        ).count()

        # pending emis
        pending_emis = db.query(EMI).filter(
            EMI.payment_status == PaymentStatus.PENDING
        ).count()

        # overdue emis
        overdue_emis = db.query(EMI).filter(
            EMI.payment_status == PaymentStatus.OVERDUE
        ).count()

        logger.info("Dashboard report fetched successfully.")

        return {
            "message": "Dashboard report fetched successfully.",
            "data": {
                "total_customers": total_customers,
                "total_loans": total_loans,
                "pending_loans": pending_loans,
                "approved_loans": approved_loans,
                "rejected_loans": rejected_loans,
                "closed_loans": closed_loans,
                "total_emis": total_emis,
                "paid_emis": paid_emis,
                "pending_emis": pending_emis,
                "overdue_emis": overdue_emis
            }
        }

    except HTTPException:

        raise

    except Exception as e:

        logger.error(f"Error fetching dashboard report : {e}")

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to fetch dashboard report."
        )