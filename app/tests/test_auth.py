# tests/test_auth.py

from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


# admin login
def test_admin_login():

    response = client.post(
        "/auth/login",
        data={
            "username": "admin@gmail.com",
            "password": "Admin@123"
        }
    )

    assert response.status_code == 200
    assert "access_token" in response.json()
    assert response.json()["token_type"] == "bearer"


# register loan officer
def test_register_loan_officer():

    # login as admin
    login = client.post(
        "/auth/login",
        data={
            "username": "admin@gmail.com",
            "password": "Admin@123"
        }
    )

    token = login.json()["access_token"]

    response = client.post(
        "/auth/register",
        headers={
            "Authorization": f"Bearer {token}"
        },
        json={
            "name": "Test Officer",
            "email": "officer@test.com",
            "password": "Officer@123",
            "role": "loan_officer"
        }
    )

    assert response.status_code == 201
    assert response.json()["message"] == "Loan officer created successfully."


# loan officer login
def test_loan_officer_login():

    response = client.post(
        "/auth/login",
        data={
            "username": "officer@test.com",
            "password": "Officer@123"
        }
    )

    assert response.status_code == 200
    assert "access_token" in response.json()