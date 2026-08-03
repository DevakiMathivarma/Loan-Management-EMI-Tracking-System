from fastapi import HTTPException, status

from app.models import UserRole


# admin only
def admin_required(current_user):

    if current_user.role != UserRole.ADMIN:

        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required."
        )

    return current_user


# loan officer only
def loan_officer_required(current_user):

    if current_user.role != UserRole.LOAN_OFFICER:

        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Loan Officer access required."
        )

    return current_user


# customer only
def customer_required(current_user):

    if current_user.role != UserRole.CUSTOMER:

        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Customer access required."
        )

    return current_user


# admin or loan officer
def admin_or_loan_officer_required(current_user):

    if current_user.role not in [
        UserRole.ADMIN,
        UserRole.LOAN_OFFICER
    ]:

        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin or Loan Officer access required."
        )

    return current_user