# app/main.py

import logging
import os

from fastapi import FastAPI

from app.db import Base, SessionLocal, engine
from app.models import User, UserRole
from app.routes.auth import router as auth_router
from app.routes.customer import router as customer_router
from app.routes.loan import router as loan_router
from app.routes.emi import router as emi_router
from app.routes.report import router as report_router
from app.utils.auth import hash_password


# create logs directory
os.makedirs("app/logs", exist_ok=True)


# logger configuration
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    handlers=[
        logging.FileHandler("app/logs/application.log"),
        logging.StreamHandler()
    ]
)


# logger
logger = logging.getLogger(__name__)


# create database tables
Base.metadata.create_all(bind=engine)


# fastapi app
app = FastAPI(
    title="Loan Management & EMI Tracking System",
    version="1.0.0"
)


# include routes
app.include_router(auth_router)

app.include_router(customer_router)

app.include_router(loan_router)

app.include_router(emi_router)

app.include_router(report_router)


# startup event
@app.on_event("startup")
def startup():

    create_default_admin()


# create default admin
def create_default_admin():

    db = SessionLocal()

    try:

        # check admin
        admin = db.query(User).filter(
            User.role == UserRole.ADMIN
        ).first()

        if admin:

            logger.info("Default admin already exists.")

            return

        # create admin
        admin = User(
            name="Admin",
            email="admin@gmail.com",
            password=hash_password("Admin@123"),
            role=UserRole.ADMIN,
            is_active=True
        )

        # save admin
        db.add(admin)

        db.commit()

        logger.info("Default admin created successfully.")

    except Exception as e:

        db.rollback()

        logger.error(f"Default admin creation failed : {e}")

    finally:

        db.close()


# root endpoint
@app.get("/")
def root():

    return {
        "message": "Loan Management & EMI Tracking System API is running."
    }