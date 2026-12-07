from fastapi.testclient import TestClient

from app.core.auth import create_access_token
from app.main import _inventory, app, seed_default_data


client = TestClient(app)


def setup_function():
    _inventory.clear()
    seed_default_data()


def test_health_endpoint():
    resp = client.get("/api/health")
    assert resp.status_code == 200
    assert resp.json() == {"status": "healthy", "service": "FreshCart"}


def test_login_and_me_profile():
    resp = client.post("/api/auth/token", data={"username": "buyer", "password": "buyer-dev-pass"})
    assert resp.status_code == 200
    token = resp.json()["access_token"]

    me = client.get("/api/me", headers={"Authorization": f"Bearer {token}"})
    assert me.status_code == 200
    assert me.json()["username"] == "buyer"
    assert "orders:reserve" in me.json()["permissions"]


def test_rbac_blocks_customer_from_creating_inventory():
    buyer_token = create_access_token("buyer", role="customer", permissions=["orders:reserve"])
    resp = client.post(
        "/api/inventory",
        json={"sku": "MILK-01", "name": "Fresh Milk", "price_cents": 220, "stock": 10},
        headers={"Authorization": f"Bearer {buyer_token}"},
    )
    assert resp.status_code == 403

    admin_token = create_access_token("admin", role="admin", permissions=["inventory:write"])
    ok = client.post(
        "/api/inventory",
        json={"sku": "MILK-01", "name": "Fresh Milk", "price_cents": 220, "stock": 10},
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert ok.status_code == 201
    assert ok.json()["version"] == 1


def test_optimistic_concurrency_prevents_stale_reservation():
    buyer_token = create_access_token("buyer", role="customer", permissions=["orders:reserve"])
    headers = {"Authorization": f"Bearer {buyer_token}"}

    r1 = client.post(
        "/api/inventory/ORG-APPLE-01/reserve",
        json={"quantity": 5, "expected_version": 1},
        headers=headers,
    )
    assert r1.status_code == 200
    assert r1.json()["stock"] == 20
    assert r1.json()["version"] == 2

    # Replaying version 1 must fail with 409 Conflict
    stale = client.post(
        "/api/inventory/ORG-APPLE-01/reserve",
        json={"quantity": 5, "expected_version": 1},
        headers=headers,
    )
    assert stale.status_code == 409
