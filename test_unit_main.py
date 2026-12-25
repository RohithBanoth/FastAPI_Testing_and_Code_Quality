"""Unit tests for the in-memory Product CRUD app.

Run from the project folder with python -m pytest test_unit_main.py -v
"""

from itertools import count

import pytest
from fastapi import HTTPException

import main
from schemas import ProductRequest, ProductResponse


@pytest.fixture(autouse=True)
def reset_products(monkeypatch):
    """Start each test with an empty product store and IDs starting at 1."""
    monkeypatch.setattr(main, "products", {})
    monkeypatch.setattr(main, "product_ids", count(1))


def test_health_check():
    """Verify that the application reports a healthy status."""
    result = main.health_check()
    assert result == {"status": "healthy"}


def test_create_product():
    """Verify that the new product is stored and returned."""
    data = ProductRequest(name="Laptop", price=50000)
    product = main.create_product(data)
    assert product.id == 1
    assert product.name == "Laptop"
    assert product.price == 50000
    assert main.products[1] == product


def test_create_product_generates_unique_ids():
    """Verify that two products receive distinct IDs and both remain stored."""
    first = main.create_product(ProductRequest(name="Laptop", price=50000))
    second = main.create_product(ProductRequest(name="Mouse", price=500))
    assert first.id == 1
    assert second.id == 2
    assert main.products == {1: first, 2: second}


def test_get_products_when_empty():
    """Verify that an empty product store returns an empty list."""
    result = main.get_products()
    assert isinstance(result, list)
    assert not result


def test_get_all_products():
    """Verify that all stored products are returned in insertion order."""
    laptop = ProductResponse(id=1, name="Laptop", price=50000)
    mouse = ProductResponse(id=2, name="Mouse", price=500)
    main.products.update({1: laptop, 2: mouse})
    result = main.get_products()
    assert result == [laptop, mouse]


def test_find_existing_product():
    """Verify that the lookup helper finds a product by ID."""
    mouse = ProductResponse(id=7, name="Mouse", price=500)
    main.products[7] = mouse
    assert main.find_product(7) == mouse


def test_find_missing_product():
    """Verify that looking up a missing product raises a 404 error."""
    with pytest.raises(HTTPException) as error:
        main.find_product(99)
    assert error.value.status_code == 404
    assert error.value.detail == "Product not found"


def test_get_product_by_id():
    """Verify that the requested ID selects the correct product."""
    main.products[1] = ProductResponse(id=1, name="Laptop", price=50000)
    main.products[2] = ProductResponse(id=2, name="Mouse", price=500)
    product = main.get_product(2)
    assert product.id == 2
    assert product.name == "Mouse"
    assert product.price == 500


def test_update_existing_product():
    """Verify that updating the name and price preserves the product ID."""
    main.products[3] = ProductResponse(id=3, name="Keyboard", price=1000)
    data = ProductRequest(name="Wireless Keyboard", price=1500)
    updated = main.update_product(3, data)
    expected = ProductResponse(id=3, name="Wireless Keyboard", price=1500)
    assert updated == expected
    assert main.products == {3: expected}


def test_update_missing_product():
    """Verify that updating a missing product raises 404 and creates nothing."""
    data = ProductRequest(name="Keyboard", price=1500)
    with pytest.raises(HTTPException) as error:
        main.update_product(99, data)
    assert error.value.status_code == 404
    assert error.value.detail == "Product not found"
    assert isinstance(main.products, dict)
    assert not main.products


def test_delete_existing_product():
    """Verify that deletion removes only the requested product."""
    mouse = ProductResponse(id=1, name="Mouse", price=500)
    main.products[1] = mouse
    main.products[2] = ProductResponse(id=2, name="Mobile", price=20000)
    result = main.delete_product(2)
    assert result is None
    assert main.products == {1: mouse}


def test_delete_missing_product():
    """Verify that a failed deletion leaves the existing product untouched."""
    mouse = ProductResponse(id=1, name="Mouse", price=500)
    main.products[1] = mouse
    with pytest.raises(HTTPException) as error:
        main.delete_product(99)
    assert error.value.status_code == 404
    assert error.value.detail == "Product not found"
    assert main.products == {1: mouse}
