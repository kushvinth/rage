"""
Integration Tests for rage Real-World Payment Platform
"""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from database import Base, get_db
from main import app
import models
import os

# Setup Test Database (In-Memory for speed and isolation)
SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"
engine = create_engine(
    SQLALCHEMY_DATABASE_URL, 
    connect_args={"check_same_thread": False},
    poolclass=StaticPool
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db

client = TestClient(app)

@pytest.fixture(scope="module")
def test_db_setup():
    # Create tables
    Base.metadata.create_all(bind=engine)
    yield
    # Drop tables
    Base.metadata.drop_all(bind=engine)

@pytest.fixture(scope="module")
def alice_token(test_db_setup):
    # Create Alice
    client.post(
        "/auth/signup",
        json={
            "email": "alice@example.com",
            "phone": "9876543210",
            "full_name": "Alice Wonderland",
            "password": "securepassword123",
            "pin": "1234"
        }
    )
    # Login Alice
    response = client.post(
        "/auth/token",
        data={"username": "alice@example.com", "password": "securepassword123"}
    )
    return response.json()["access_token"]

@pytest.fixture(scope="module")
def bob_upi(test_db_setup):
    # Create Bob
    client.post(
        "/auth/signup",
        json={
            "email": "bob@example.com",
            "phone": "1234567890",
            "full_name": "Bob Builder",
            "password": "securepassword123",
            "pin": "5678"
        }
    )
    return "1234567890@rage"

def test_signup_flow(test_db_setup):
    response = client.post(
        "/auth/signup",
        json={
            "email": "charlie@example.com",
            "phone": "5555555555",
            "full_name": "Charlie Chaplin",
            "password": "securepassword123",
            "pin": "9999"
        }
    )
    assert response.status_code == 200
    data = response.json()
    assert data["email"] == "charlie@example.com"
    assert data["wallet"]["balance"] == 1000.0

def test_login_flow(test_db_setup):
    # Charlie logs in
    response = client.post(
        "/auth/token",
        data={"username": "charlie@example.com", "password": "securepassword123"}
    )
    assert response.status_code == 200
    assert "access_token" in response.json()

def test_transfer_money(alice_token, bob_upi):
    headers = {"Authorization": f"Bearer {alice_token}"}

    # Transfer to Bob
    response = client.post(
        "/transactions/transfer",
        json={
            "amount": 500.0,
            "receiver_upi_id": bob_upi,
            "note": "Test payment"
        },
        headers=headers
    )
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "COMPLETED"
    assert data["amount"] == 500.0

    # Verify Balances
    me_res = client.get("/users/me", headers=headers)
    assert me_res.json()["wallet"]["balance"] == 500.0

def test_insufficient_funds(alice_token, bob_upi):
    headers = {"Authorization": f"Bearer {alice_token}"}

    # Try to transfer 10000 (Balance is now 500)
    response = client.post(
        "/transactions/transfer",
        json={
            "amount": 10000.0,
            "receiver_upi_id": bob_upi
        },
        headers=headers
    )
    assert response.status_code == 400
    assert response.json()["detail"] == "Insufficient funds"

def test_verify_pin(alice_token):
    headers = {"Authorization": f"Bearer {alice_token}"}
    
    # Verify correct PIN
    response = client.post(
        "/auth/verify-pin",
        json={"pin": "1234"},
        headers=headers
    )
    assert response.status_code == 200
    assert response.json()["valid"] is True
    
    # Verify wrong PIN
    response = client.post(
        "/auth/verify-pin",
        json={"pin": "0000"},
        headers=headers
    )
    assert response.status_code == 200
    assert response.json()["valid"] is False

def test_contacts_crud(alice_token):
    headers = {"Authorization": f"Bearer {alice_token}"}
    
    # Add contact
    response = client.post(
        "/contacts",
        json={
            "name": "Test Contact",
            "phone": "1111111111",
            "upi_id": "test@upi",
            "is_favorite": True
        },
        headers=headers
    )
    assert response.status_code == 200
    contact_id = response.json()["id"]
    
    # List contacts
    response = client.get("/contacts", headers=headers)
    assert response.status_code == 200
    assert len(response.json()) >= 1
    
    # Delete contact
    response = client.delete(f"/contacts/{contact_id}", headers=headers)
    assert response.status_code == 200
