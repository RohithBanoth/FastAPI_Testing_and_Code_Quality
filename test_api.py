"""Test the in-memory Product CRUD API using FastAPI's TestClient."""

from itertools import count

import pytest
from fastapi.testclient import TestClient

import main

client = TestClient(main.app)


@pytest.fixture(autouse=True)
def reset_products(monkeypatch):
    """Start each test with an empty product store and IDs starting at 1."""
    monkeypatch.setattr(main, "products", {})
    monkeypatch.setattr(main, "product_ids", count(1))


def test_health_check():
    """Check that the health endpoint returns 200 and a healthy status."""
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}


def test_create_product():
    """Check that creating a product returns 201 and the expected fields."""
    data = {"name": "Laptop", "price": 50000}
    response = client.post("/products", json=data)
    assert response.status_code == 201
    product = response.json()
    assert product["id"] == 1
    assert product["name"] == "Laptop"
    assert product["price"] == 50000


def test_get_empty_products():
    """Check that the API returns an empty list before any products are added."""
    response = client.get("/products")
    assert response.status_code == 200
    assert response.json() == []


def test_get_all_products():
    """Check that the API lists both products in creation order."""
    client.post("/products", json={"name": "Laptop", "price": 50000})
    client.post("/products", json={"name": "Mouse", "price": 500})
    response = client.get("/products")
    assert response.status_code == 200
    products = response.json()
    assert len(products) == 2
    assert products[0] == {"id": 1, "name": "Laptop", "price": 50000}
    assert products[1] == {"id": 2, "name": "Mouse", "price": 500}


def test_get_product_by_id():
    """Check that the API returns the product with the requested ID."""
    client.post("/products", json={"name": "Mouse", "price": 500})
    response = client.get("/products/1")
    assert response.status_code == 200
    assert response.json() == {"id": 1, "name": "Mouse", "price": 500}


def test_update_product():
    """Check that an updated name and price are saved under the same ID."""
    client.post("/products", json={"name": "Keyboard", "price": 1000})
    data = {"name": "Wireless Keyboard", "price": 1500}
    response = client.put("/products/1", json=data)
    assert response.status_code == 200
    expected = {"id": 1, "name": "Wireless Keyboard", "price": 1500}
    assert response.json() == expected
    saved = client.get("/products/1")
    assert saved.json() == expected


def test_delete_product():
    """Check that deletion returns an empty response and the product is gone."""
    client.post("/products", json={"name": "Mobile", "price": 20000})
    response = client.delete("/products/1")
    assert response.status_code == 204
    assert response.text == ""
    check = client.get("/products/1")
    assert check.status_code == 404


def test_get_missing_product():
    """Check that requesting a missing product returns 404."""
    response = client.get("/products/99")
    assert response.status_code == 404
    assert response.json() == {"detail": "Product not found"}


def test_update_missing_product():
    """Check that updating a missing product returns 404 and creates nothing."""
    data = {"name": "Keyboard", "price": 1500}
    response = client.put("/products/99", json=data)
    assert response.status_code == 404
    assert response.json() == {"detail": "Product not found"}
    check = client.get("/products")
    assert check.json() == []


def test_delete_missing_product():
    """Check that deleting a missing product returns 404."""
    response = client.delete("/products/99")
    assert response.status_code == 404
    assert response.json() == {"detail": "Product not found"}


def test_invalid_product_id():
    """Check that the API rejects a non-integer product ID."""
    response = client.get("/products/abc")
    assert response.status_code == 422
    errors = response.json()["detail"]
    assert errors[0]["loc"] == ["path", "product_id"]


def test_invalid_update():
    """Check that a rejected update leaves the original product unchanged."""
    client.post("/products", json={"name": "Keyboard", "price": 1000})
    data = {"name": "Keyboard", "price": 0}
    response = client.put("/products/1", json=data)
    assert response.status_code == 422
    check = client.get("/products/1")
    assert check.json() == {"id": 1, "name": "Keyboard", "price": 1000}


def test_empty_name():
    """Check that an empty name prevents product creation."""
    data = {"name": "", "price": 500}
    response = client.post("/products", json=data)
    assert response.status_code == 422
    errors = response.json()["detail"]
    assert errors[0]["loc"] == ["body", "name"]
    check = client.get("/products")
    assert check.json() == []


def test_missing_name():
    """Check that a missing name prevents product creation."""
    data = {"price": 500}
    response = client.post("/products", json=data)
    assert response.status_code == 422
    errors = response.json()["detail"]
    assert errors[0]["loc"] == ["body", "name"]
    check = client.get("/products")
    assert check.json() == []


def test_missing_price():
    """Check that a missing price prevents product creation."""
    data = {"name": "Mouse"}
    response = client.post("/products", json=data)
    assert response.status_code == 422
    errors = response.json()["detail"]
    assert errors[0]["loc"] == ["body", "price"]
    check = client.get("/products")
    assert check.json() == []


def test_zero_price():
    """Check that a zero price prevents product creation."""
    data = {"name": "Mouse", "price": 0}
    response = client.post("/products", json=data)
    assert response.status_code == 422
    errors = response.json()["detail"]
    assert errors[0]["loc"] == ["body", "price"]
    check = client.get("/products")
    assert check.json() == []


def test_negative_price():
    """Check that a negative price prevents product creation."""
    data = {"name": "Mouse", "price": -100}
    response = client.post("/products", json=data)
    assert response.status_code == 422
    errors = response.json()["detail"]
    assert errors[0]["loc"] == ["body", "price"]
    check = client.get("/products")
    assert check.json() == []


def test_invalid_price_type():
    """Check that a non-numeric price prevents product creation."""
    data = {"name": "Mouse", "price": "abc"}
    response = client.post("/products", json=data)
    assert response.status_code == 422
    errors = response.json()["detail"]
    assert errors[0]["loc"] == ["body", "price"]
    check = client.get("/products")
    assert check.json() == []
