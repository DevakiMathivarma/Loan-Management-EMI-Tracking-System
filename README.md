# Loan Management & EMI Tracking System

## Project Overview

The Loan Management & EMI Tracking System is a RESTful API built using FastAPI that allows banks or financial institutions to manage customers, loan applications, EMI schedules, and reports. The application follows a clean architecture with role-based authentication and authorization using JWT.

---

# Tech Stack

* Python 3.9+
* FastAPI
* SQLAlchemy
* Pydantic
* SQLite / PostgreSQL
* JWT Authentication
* Uvicorn

---

# Features

* JWT Authentication
* Role-Based Authorization
* Default Admin Creation
* Customer Management
* Loan Management
* Automatic EMI Generation
* EMI Payment Tracking
* Dashboard Reports
* Loan Search
* EMI Filter
* Overdue EMI Reports
* Pagination
* Logging
* Swagger Documentation

---

# User Roles

* Admin
* Loan Officer
* Customer

---

# Project Structure

```text
app
│
├── routes
├── services
├── schemas
├── models.py
├── db.py
├── dependencies.py
├── utils
├── logs
├── main.py
└── .env
```

---

# Clone Repository

```bash
git clone <repository_url>
```

```bash
cd Loan-Management-System
```

---

# Create Virtual Environment

### Windows

```bash
python -m venv .venv
```

```bash
.venv\Scripts\activate
```

### Linux / Mac

```bash
python3 -m venv .venv
```

```bash
source .venv/bin/activate
```

---

# Install Dependencies

```bash
pip install -r requirements.txt
```

---

# Environment Variables

Create a **.env** file inside the project root.

```env
DATABASE_URL=sqlite:///./loan_management.db

SECRET_KEY=your_secret_key

ALGORITHM=HS256

ACCESS_TOKEN_EXPIRE_MINUTES=60
```

For PostgreSQL

```env
DATABASE_URL=postgresql://username:password@localhost:5432/loan_db
```

---

# Run the Application

```bash
uvicorn app.main:app --reload
```

---

# Swagger Documentation

Open:

```
http://127.0.0.1:8000/docs
```

---

# Default Admin

The application automatically creates a default administrator on startup.

| Email                                     | Password  |
| ----------------------------------------- | --------- |
| [admin@gmail.com](mailto:admin@gmail.com) | Admin@123 |

---

# Authentication Flow

1. Login as Admin.
2. Create Loan Officers.
3. Create Customers.
4. Login as Customer.
5. Apply for Loan.
6. Loan Officer Approves or Rejects Loan.
7. EMI Schedule is Generated Automatically.
8. Customer Pays EMIs.
9. Loan Closes Automatically after all EMIs are paid.

---

# API Modules

## Authentication

* POST /auth/register
* POST /auth/login

---

## Customer Management

* POST /customers
* GET /customers
* GET /customers/{customer_id}
* PUT /customers/{customer_id}
* DELETE /customers/{customer_id}

---

## Loan Management

* POST /loans
* GET /loans
* GET /loans/{loan_id}
* PUT /loans/{loan_id}
* GET /loans/{loan_id}/emis

---

## EMI Management

* GET /emis
* PUT /emis/{emi_id}/pay

---

## Reports

* GET /reports/dashboard
* GET /reports/loans
* GET /reports/emis
* GET /reports/overdue-emis

---

# Business Rules

* Only Admin can create Loan Officers.
* Only Admin can create Customers.
* Customers can apply for loans.
* Loan Officers can approve or reject loans.
* Loan approval requires a minimum credit score of 650.
* EMI schedules are generated automatically after loan approval.
* Customers cannot pay the same EMI twice.
* Loans are automatically marked as Closed after all EMIs are paid.
* Customers can only view their own loans and EMIs.
* Admin and Loan Officers can view all records.

---

# Running Tests

Run all tests

```bash
pytest
```

Run a specific test

```bash
pytest tests/test_auth.py
```

```bash
pytest tests/test_customer.py
```

```bash
pytest tests/test_loan.py
```

```bash
pytest tests/test_emi.py
```

---

# Logging

Application logs are stored in:

```text
app/logs/application.log
```

---

