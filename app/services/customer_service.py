

import logging
import math

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models import Customer, User, UserRole
from app.schemas.customer import CustomerCreate
from app.utils.auth import hash_password


# logger
logger = logging.getLogger(__name__)


# create customer
def create_customer(
    customer_data: CustomerCreate,
    current_user: User,
    db: Session
):

    try:

        # check email
        existing_user = db.query(User).filter(User.email == customer_data.email).first()

        if existing_user:

            logger.warning("Email already exists.")

            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already exists."
            )

        # check phone
        existing_customer = db.query(Customer).filter(Customer.phone == customer_data.phone).first()

        if existing_customer:

            logger.warning("Phone number already exists.")

            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Phone number already exists."
            )

        # create user
        user = User(
            name=customer_data.name,
            email=customer_data.email,
            password=hash_password(customer_data.password),
            role=UserRole.CUSTOMER,
            is_active=True
        )

        # save user
        db.add(user)

        db.commit()

        db.refresh(user)

        # create customer
        customer = Customer(
            user_id=user.id,
            phone=customer_data.phone,
            address=customer_data.address,
            credit_score=customer_data.credit_score,
            created_by=current_user.id
        )

        # save customer
        db.add(customer)

        db.commit()

        db.refresh(customer)

        logger.info("Customer created successfully.")

        return {
            "message": "Customer created successfully.",
            "data": customer
        }

    except HTTPException:

        raise

    except Exception as e:

        db.rollback()

        logger.error(f"Error creating customer : {e}")

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create customer."
        )


# get all customers
def get_customers(
    page: int,
    limit: int,
    db: Session
):

    try:

        # count customers
        total_records = db.query(Customer).count()

        # calculate pages
        total_pages = math.ceil(total_records / limit) if total_records > 0 else 1

        # get customers
        customers = db.query(Customer).offset((page - 1) * limit).limit(limit).all()

        logger.info("Customers fetched successfully.")

        return {
            "message": "Customers fetched successfully.",
            "total_records": total_records,
            "total_pages": total_pages,
            "current_page": page,
            "page_size": limit,
            "data": customers
        }

    except Exception as e:

        logger.error(f"Error fetching customers : {e}")

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to fetch customers."
        )

from app.schemas.customer import CustomerUpdate


# get customer by id
def get_customer_by_id(
    customer_id: int,
    db: Session
):

    try:

        # get customer
        customer = db.query(Customer).filter(Customer.id == customer_id).first()

        if not customer:

            logger.warning("Customer not found.")

            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Customer not found."
            )

        logger.info("Customer fetched successfully.")

        return {
            "message": "Customer fetched successfully.",
            "data": customer
        }

    except HTTPException:

        raise

    except Exception as e:

        logger.error(f"Error fetching customer : {e}")

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to fetch customer."
        )


# update customer
def update_customer(
    customer_id: int,
    customer_data: CustomerUpdate,
    db: Session
):

    try:

        # get customer
        customer = db.query(Customer).filter(Customer.id == customer_id).first()

        if not customer:

            logger.warning("Customer not found.")

            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Customer not found."
            )

        # get updated fields
        update_data = customer_data.model_dump(exclude_unset=True)

        # check phone
        if "phone" in update_data:

            existing_customer = db.query(Customer).filter(
                Customer.phone == update_data["phone"],
                Customer.id != customer_id
            ).first()

            if existing_customer:

                logger.warning("Phone number already exists.")

                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Phone number already exists."
                )

        # update customer
        for field, value in update_data.items():

            setattr(customer, field, value)

        # save changes
        db.commit()

        db.refresh(customer)

        logger.info("Customer updated successfully.")

        return {
            "message": "Customer updated successfully.",
            "data": customer
        }

    except HTTPException:

        raise

    except Exception as e:

        db.rollback()

        logger.error(f"Error updating customer : {e}")

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update customer."
        )


# delete customer
def delete_customer(
    customer_id: int,
    db: Session
):

    try:

        # get customer
        customer = db.query(Customer).filter(Customer.id == customer_id).first()

        if not customer:

            logger.warning("Customer not found.")

            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Customer not found."
            )

        # get user
        user = db.query(User).filter(User.id == customer.user_id).first()

        # delete customer
        db.delete(customer)

        # delete user
        if user:

            db.delete(user)

        # save changes
        db.commit()

        logger.info("Customer deleted successfully.")

        return {
            "message": "Customer deleted successfully."
        }

    except HTTPException:

        raise

    except Exception as e:

        db.rollback()

        logger.error(f"Error deleting customer : {e}")

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to delete customer."
        )