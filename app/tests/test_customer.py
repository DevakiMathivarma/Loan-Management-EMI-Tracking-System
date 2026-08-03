# tests/test_customer.py

from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


# get admin token
def get_admin_token():

    response = client.post(
        "/auth/login",
        data={
            "username": "admin@gmail.com",
            "password": "Admin@123"
        }
    )

    return response.json()["access_token"]


# create customer
def test_create_customer():

    token = get_admin_token()

    response = client.post(
        "/customers",
        headers={
            "Authorization": f"Bearer {token}"
        },
        json={
            "name": "Arun",
            "email": "arun@gmail.com",
            "password": "Arun@123",
            "phone": "9876543210",
            "address": "Chennai",
            "credit_score": 780
        }
    )

    assert response.status_code == 201
    assert response.json()["message"] == "Customer created successfully."


# get all customers
def test_get_customers():

    token = get_admin_token()

    response = client.get(
        "/customers",
        headers={
            "Authorization": f"Bearer {token}"
        }
    )

    assert response.status_code == 200


# get customer by id
def test_get_customer_by_id():

    token = get_admin_token()

    response = client.get(
        "/customers/1",
        headers={
            "Authorization": f"Bearer {token}"
        }
    )

    assert response.status_code == 200


# update customer
def test_update_customer():

    token = get_admin_token()

    response = client.put(
        "/customers/1",
        headers={
            "Authorization": f"Bearer {token}"
        },
        json={
            "address": "Madurai",
            "credit_score": 800
        }
    )

    assert response.status_code == 200
    assert response.json()["message"] == "Customer updated successfully."


# delete customer
def test_delete_customer():

    token = get_admin_token()

    response = client.delete(
        "/customers/1",
        headers={
            "Authorization": f"Bearer {token}"
        }
    )

    assert response.status_code == 200
    assert response.json()["message"] == "Customer deleted successfully."