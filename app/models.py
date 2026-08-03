# app/models.py

from enum import Enum

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    Column,
    Date,
    DateTime,
    Enum as SQLEnum,
    Float,
    ForeignKey,
    Integer,
    String,
)
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.db import Base


# user roles
class UserRole(str, Enum):
    ADMIN = "admin"
    LOAN_OFFICER = "loan_officer"
    CUSTOMER = "customer"


# loan status
class LoanStatus(str, Enum):
    PENDING = "Pending"
    APPROVED = "Approved"
    REJECTED = "Rejected"
    CLOSED = "Closed"


# emi payment status
class PaymentStatus(str, Enum):
    PENDING = "Pending"
    PAID = "Paid"
    OVERDUE = "Overdue"


# user model
class User(Base):

    __tablename__ = "users"

    # primary key
    id = Column(Integer, primary_key=True, index=True)

    # basic details
    name = Column(String(100), nullable=False)
    email = Column(String(120), unique=True, nullable=False, index=True)
    password = Column(String(255), nullable=False)

    # user role
    role = Column(SQLEnum(UserRole), nullable=False)

    # account status
    is_active = Column(Boolean, default=True, nullable=False)

    # timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    # customer profile
    customer = relationship(
        "Customer",
        foreign_keys="Customer.user_id",
        back_populates="user",
        uselist=False
    )

    # customers created by admin
    created_customers = relationship(
        "Customer",
        foreign_keys="Customer.created_by",
        back_populates="admin"
    )

    # loans approved by loan officer
    approved_loans = relationship(
        "Loan",
        foreign_keys="Loan.approved_by",
        back_populates="loan_officer"
    )


# customer model
class Customer(Base):

    __tablename__ = "customers"

    # table constraints
    __table_args__ = (
        CheckConstraint(
            "credit_score >= 300 AND credit_score <= 900",
            name="ck_credit_score"
        ),
    )

    # primary key
    id = Column(Integer, primary_key=True, index=True)

    # linked user
    user_id = Column(
        Integer,
        ForeignKey("users.id", ondelete="CASCADE"),
        unique=True,
        nullable=False
    )

    # customer details
    phone = Column(String(15), unique=True, nullable=False)
    address = Column(String(255), nullable=False)
    credit_score = Column(Integer, nullable=False)

    # admin who created customer
    created_by = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=False
    )

    # timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    # customer login account
    user = relationship(
        "User",
        foreign_keys=[user_id],
        back_populates="customer"
    )

    # admin relationship
    admin = relationship(
        "User",
        foreign_keys=[created_by],
        back_populates="created_customers"
    )

    # customer loans
    loans = relationship(
        "Loan",
        back_populates="customer",
        cascade="all, delete-orphan"
    )

# loan model
class Loan(Base):

    __tablename__ = "loans"

    # table constraints
    __table_args__ = (
        CheckConstraint("loan_amount > 0", name="ck_loan_amount_positive"),
        CheckConstraint("interest_rate > 0", name="ck_interest_rate_positive"),
        CheckConstraint("tenure_months > 0", name="ck_tenure_months_positive"),
    )

    # primary key
    id = Column(Integer, primary_key=True, index=True)

    # customer reference
    customer_id = Column(
        Integer,
        ForeignKey("customers.id", ondelete="CASCADE"),
        nullable=False
    )

    # loan details
    loan_type = Column(String(100), nullable=False)
    loan_amount = Column(Float, nullable=False)
    interest_rate = Column(Float, nullable=False)
    tenure_months = Column(Integer, nullable=False)

    # loan status
    approval_status = Column(
        SQLEnum(LoanStatus),
        nullable=False,
        default=LoanStatus.PENDING
    )

    # approval details
    approved_date = Column(Date, nullable=True)
    closed_date = Column(Date, nullable=True)

    # loan officer
    approved_by = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=True
    )

    # timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    # customer relationship
    customer = relationship(
        "Customer",
        back_populates="loans"
    )

    # loan officer relationship
    loan_officer = relationship(
        "User",
        foreign_keys=[approved_by],
        back_populates="approved_loans"
    )

    # loan emis
    emis = relationship(
        "EMI",
        back_populates="loan",
        cascade="all, delete-orphan"
    )


# emi model
class EMI(Base):

    __tablename__ = "emis"

    # table constraints
    __table_args__ = (
        CheckConstraint("amount > 0", name="ck_emi_amount_positive"),
    )

    # primary key
    id = Column(Integer, primary_key=True, index=True)

    # loan reference
    loan_id = Column(
        Integer,
        ForeignKey("loans.id", ondelete="CASCADE"),
        nullable=False
    )

    # emi details
    emi_number = Column(Integer, nullable=False)
    due_date = Column(Date, nullable=False)
    amount = Column(Float, nullable=False)

    # payment status
    payment_status = Column(
        SQLEnum(PaymentStatus),
        nullable=False,
        default=PaymentStatus.PENDING
    )

    # payment date
    payment_date = Column(Date, nullable=True)

    # timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    # loan relationship
    loan = relationship(
        "Loan",
        back_populates="emis"
    )