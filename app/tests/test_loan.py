# tests/test_loan.py

from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


# customer login
def get_customer_token():

    response = client.post(
        "/auth/login",
        data={
            "username": "arun@gmail.com",
            "password": "Arun@123"
        }
    )

    return response.json()["access_token"]


# loan officer login
def get_loan_officer_token():

    response = client.post(
        "/auth/login",
        data={
            "username": "officer@test.com",
            "password": "Officer@123"
        }
    )

    return response.json()["access_token"]


# apply loan
def test_create_loan():

    token = get_customer_token()

    response = client.post(
        "/loans",
        headers={
            "Authorization": f"Bearer {token}"
        },
        json={
            "loan_type": "Home Loan",
            "loan_amount": 500000,
            "interest_rate": 8.5,
            "tenure_months": 60
        }
    )

    assert response.status_code == 201
    assert response.json()["message"] == "Loan application submitted successfully."


# get all loans
def test_get_loans():

    token = get_customer_token()

    response = client.get(
        "/loans",
        headers={
            "Authorization": f"Bearer {token}"
        }
    )

    assert response.status_code == 200


# get loan by id
def test_get_loan_by_id():

    token = get_customer_token()

    response = client.get(
        "/loans/1",
        headers={
            "Authorization": f"Bearer {token}"
        }
    )

    assert response.status_code == 200


# approve loan
def test_approve_loan():

    token = get_loan_officer_token()

    response = client.put(
        "/loans/1",
        headers={
            "Authorization": f"Bearer {token}"
        },
        json={
            "approval_status": "Approved"
        }
    )

    assert response.status_code == 200
    assert response.json()["message"] == "Loan updated successfully."


# get loan emis
def test_get_loan_emis():

    token = get_customer_token()

    response = client.get(
        "/loans/1/emis",
        headers={
            "Authorization": f"Bearer {token}"
        }
    )

    assert response.status_code == 200