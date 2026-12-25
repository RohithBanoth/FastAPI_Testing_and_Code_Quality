from itertools import count

import pytest
from fastapi.testclient import TestClient

import main

# Use this client to send requests to the FastAPI app.
client = TestClient(main.app)


# Same setup as our unit tests. Each test starts empty with the next ID set to 1.
@pytest.fixture(autouse=True)
def reset_products(monkeypatch):
    monkeypatch.setattr(main, "products", {})
    monkeypatch.setattr(main, "product_ids", count(1))


# 1. Check whether the API is healthy.
def test_health_check():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}


# 2. Create a product and check each field in the response.
def test_create_product():
    data = {"name": "Laptop", "price": 50000}
    response = client.post("/products", json=data)
    assert response.status_code == 201
    product = response.json()
    assert product["id"] == 1
    assert product["name"] == "Laptop"
    assert product["price"] == 50000


# 3. Before we add anything, the list should be empty.
def test_get_empty_products():
    response = client.get("/products")
    assert response.status_code == 200
    assert response.json() == []


# 4. Add two products and check that the list contains both.
def test_get_all_products():
    client.post("/products", json={"name": "Laptop", "price": 50000})
    client.post("/products", json={"name": "Mouse", "price": 500})
    response = client.get("/products")
    assert response.status_code == 200
    products = response.json()
    assert len(products) == 2
    assert products[0] == {"id": 1, "name": "Laptop", "price": 50000}
    assert products[1] == {"id": 2, "name": "Mouse", "price": 500}


# 5. The first product in this test has ID 1.
def test_get_product_by_id():
    client.post("/products", json={"name": "Mouse", "price": 500})
    response = client.get("/products/1")
    assert response.status_code == 200
    assert response.json() == {"id": 1, "name": "Mouse", "price": 500}


# 6. Change a product and read it again to check the saved values.
def test_update_product():
    client.post("/products", json={"name": "Keyboard", "price": 1000})
    data = {"name": "Wireless Keyboard", "price": 1500}
    response = client.put("/products/1", json=data)
    assert response.status_code == 200
    expected = {"id": 1, "name": "Wireless Keyboard", "price": 1500}
    assert response.json() == expected
    saved = client.get("/products/1")
    assert saved.json() == expected


# 7. Delete a product and check that it can no longer be found.
def test_delete_product():
    client.post("/products", json={"name": "Mobile", "price": 20000})
    response = client.delete("/products/1")
    assert response.status_code == 204
    assert response.text == ""
    check = client.get("/products/1")
    assert check.status_code == 404


# 8. Look for a product that does not exist.
def test_get_missing_product():
    response = client.get("/products/99")
    assert response.status_code == 404
    assert response.json() == {"detail": "Product not found"}


# 9. Updating a missing product should leave the list empty.
def test_update_missing_product():
    data = {"name": "Keyboard", "price": 1500}
    response = client.put("/products/99", json=data)
    assert response.status_code == 404
    assert response.json() == {"detail": "Product not found"}
    check = client.get("/products")
    assert check.json() == []


# 10. Try to delete a product that does not exist.
def test_delete_missing_product():
    response = client.delete("/products/99")
    assert response.status_code == 404
    assert response.json() == {"detail": "Product not found"}


# 11. The product ID in the URL must be an integer.
def test_invalid_product_id():
    response = client.get("/products/abc")
    assert response.status_code == 422
    errors = response.json()["detail"]
    assert errors[0]["loc"] == ["path", "product_id"]


# 12. A rejected price change should leave the original product unchanged.
def test_invalid_update():
    client.post("/products", json={"name": "Keyboard", "price": 1000})
    data = {"name": "Keyboard", "price": 0}
    response = client.put("/products/1", json=data)
    assert response.status_code == 422
    check = client.get("/products/1")
    assert check.json() == {"id": 1, "name": "Keyboard", "price": 1000}


# For tests 13 to 18, FastAPI returns a list of validation errors in "detail".
# The first error is errors[0]. Its "loc" tells us which input caused the error.


# 13. Send an empty name.
def test_empty_name():
    data = {"name": "", "price": 500}
    response = client.post("/products", json=data)
    assert response.status_code == 422
    errors = response.json()["detail"]
    assert errors[0]["loc"] == ["body", "name"]
    check = client.get("/products")
    assert check.json() == []


# 14. Leave out the name.
def test_missing_name():
    data = {"price": 500}
    response = client.post("/products", json=data)
    assert response.status_code == 422
    errors = response.json()["detail"]
    assert errors[0]["loc"] == ["body", "name"]
    check = client.get("/products")
    assert check.json() == []


# 15. Leave out the price.
def test_missing_price():
    data = {"name": "Mouse"}
    response = client.post("/products", json=data)
    assert response.status_code == 422
    errors = response.json()["detail"]
    assert errors[0]["loc"] == ["body", "price"]
    check = client.get("/products")
    assert check.json() == []


# 16. Send a price of zero.
def test_zero_price():
    data = {"name": "Mouse", "price": 0}
    response = client.post("/products", json=data)
    assert response.status_code == 422
    errors = response.json()["detail"]
    assert errors[0]["loc"] == ["body", "price"]
    check = client.get("/products")
    assert check.json() == []


# 17. Send a negative price.
def test_negative_price():
    data = {"name": "Mouse", "price": -100}
    response = client.post("/products", json=data)
    assert response.status_code == 422
    errors = response.json()["detail"]
    assert errors[0]["loc"] == ["body", "price"]
    check = client.get("/products")
    assert check.json() == []


# 18. Send text that cannot be converted to a number.
def test_invalid_price_type():
    data = {"name": "Mouse", "price": "abc"}
    response = client.post("/products", json=data)
    assert response.status_code == 422
    errors = response.json()["detail"]
    assert errors[0]["loc"] == ["body", "price"]
    check = client.get("/products")
    assert check.json() == []
