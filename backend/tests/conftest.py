"""
Shared fixtures for Punto Cero Legal pytest suite.
Tests run against a live local server at http://127.0.0.1:8000.
"""
import os
import pytest
import requests

BASE_URL = os.environ.get("TEST_API_URL", "http://127.0.0.1:8000")
API = f"{BASE_URL}/api"

FIRM_OWNER = {"email": "firma@puntocerolegal.com", "password": "Firma2025!"}
ADMIN = {"email": "darwin@puntocerolegal.com", "password": "Admin2025!"}
LAWYER = {"email": "abogado@puntocerolegal.com", "password": "Abogado2025!"}

FIRM_ID = "6a525041524d422c4157c6b6"
FIRM_OWNER_ID = "6a46e957c85a8e1e0d2fb244"


def _login(creds):
    r = requests.post(f"{API}/auth/login", json=creds, timeout=10)
    assert r.status_code == 200, f"Login failed for {creds['email']}: {r.status_code} {r.text}"
    return r.json()["access_token"]


def _headers(token):
    return {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}


@pytest.fixture(scope="session")
def api():
    return API


@pytest.fixture(scope="session")
def firm_owner_token():
    return _login(FIRM_OWNER)


@pytest.fixture(scope="session")
def admin_token():
    return _login(ADMIN)


@pytest.fixture(scope="session")
def lawyer_token():
    return _login(LAWYER)


@pytest.fixture(scope="session")
def firm_owner_headers(firm_owner_token):
    return _headers(firm_owner_token)


@pytest.fixture(scope="session")
def admin_headers(admin_token):
    return _headers(admin_token)


@pytest.fixture(scope="session")
def lawyer_headers(lawyer_token):
    return _headers(lawyer_token)


@pytest.fixture(scope="session")
def firm_id():
    return FIRM_ID


@pytest.fixture(scope="session")
def firm_owner_id():
    return FIRM_OWNER_ID
