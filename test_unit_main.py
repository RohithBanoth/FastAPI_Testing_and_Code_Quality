"""Unit tests for the in-memory Product CRUD app.
Run from the project folder with python -m pytest test_unit.py -v --noconftest
"""

from itertools import count

import pytest
from fastapi import HTTPException

import main
from schemas import ProductRequest, ProductResponse


# Each test gets an empty dictionary and IDs starting at 1.
# Pytest restores the original values after the test.
@pytest.fixture(autouse=True)
def reset_products(monkeypatch):
    monkeypatch.setattr(main, "products", {})
    monkeypatch.setattr(main, "product_ids", count(1))


# 1. Check the health response.
def test_health_check():
    result = main.health_check()
    assert result == {"status": "healthy"}


# 2. Verify both the returned product and the stored product.
def test_create_product():
    data = ProductRequest(name="Laptop", price=50000)
    product = main.create_product(data)
    assert product.id == 1
    assert product.name == "Laptop"
    assert product.price == 50000
    assert main.products[1] == product


# 3. Creating a second product must preserve the first one.
def test_create_product_generates_unique_ids():
    first = main.create_product(ProductRequest(name="Laptop", price=50000))
    second = main.create_product(ProductRequest(name="Mouse", price=500))
    assert first.id == 1
    assert second.id == 2
    assert main.products == {1: first, 2: second}


# 4. A fresh product list is empty.
def test_get_products_when_empty():
    assert main.get_products() == []


# 5. Seed the dictionary directly so this test can run without create_product().
def test_get_all_products():
    laptop = ProductResponse(id=1, name="Laptop", price=50000)
    mouse = ProductResponse(id=2, name="Mouse", price=500)
    main.products.update({1: laptop, 2: mouse})
    result = main.get_products()
    assert result == [laptop, mouse]


# 6. Look up an existing product using the helper function.
def test_find_existing_product():
    mouse = ProductResponse(id=7, name="Mouse", price=500)
    main.products[7] = mouse
    assert main.find_product(7) == mouse


# 7. A missing ID should raise a 404 exception.
def test_find_missing_product():
    with pytest.raises(HTTPException) as error:
        main.find_product(99)
    assert error.value.status_code == 404
    assert error.value.detail == "Product not found"


# 8. Ask for the second product to verify that the ID controls the result.
def test_get_product_by_id():
    main.products[1] = ProductResponse(id=1, name="Laptop", price=50000)
    main.products[2] = ProductResponse(id=2, name="Mouse", price=500)
    product = main.get_product(2)
    assert product.id == 2
    assert product.name == "Mouse"
    assert product.price == 500


# 9. Change both fields while keeping the same product ID.
def test_update_existing_product():
    main.products[3] = ProductResponse(id=3, name="Keyboard", price=1000)
    data = ProductRequest(name="Wireless Keyboard", price=1500)
    updated = main.update_product(3, data)
    expected = ProductResponse(id=3, name="Wireless Keyboard", price=1500)
    assert updated == expected
    assert main.products == {3: expected}


# 10. Updating a missing product must leave the dictionary empty.
def test_update_missing_product():
    data = ProductRequest(name="Keyboard", price=1500)
    with pytest.raises(HTTPException) as error:
        main.update_product(99, data)
    assert error.value.status_code == 404
    assert error.value.detail == "Product not found"
    assert main.products == {}


# 11. Delete only the requested product.
def test_delete_existing_product():
    mouse = ProductResponse(id=1, name="Mouse", price=500)
    main.products[1] = mouse
    main.products[2] = ProductResponse(id=2, name="Mobile", price=20000)
    result = main.delete_product(2)
    assert result is None
    assert main.products == {1: mouse}


# 12. A failed deletion must leave the existing product untouched.
def test_delete_missing_product():
    mouse = ProductResponse(id=1, name="Mouse", price=500)
    main.products[1] = mouse
    with pytest.raises(HTTPException) as error:
        main.delete_product(99)
    assert error.value.status_code == 404
    assert error.value.detail == "Product not found"
    assert main.products == {1: mouse}
