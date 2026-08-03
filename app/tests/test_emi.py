# tests/test_emi.py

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


# admin login
def get_admin_token():

    response = client.post(
        "/auth/login",
        data={
            "username": "admin@gmail.com",
            "password": "Admin@123"
        }
    )

    return response.json()["access_token"]


# get all emis
def test_get_all_emis():

    token = get_admin_token()

    response = client.get(
        "/emis",
        headers={
            "Authorization": f"Bearer {token}"
        }
    )

    assert response.status_code == 200


# get own emis
def test_get_own_emis():

    token = get_customer_token()

    response = client.get(
        "/emis",
        headers={
            "Authorization": f"Bearer {token}"
        }
    )

    assert response.status_code == 200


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


# pay emi
def test_pay_emi():

    token = get_customer_token()

    response = client.put(
        "/emis/1/pay",
        headers={
            "Authorization": f"Bearer {token}"
        }
    )

    assert response.status_code == 200
    assert response.json()["message"] == "EMI paid successfully."