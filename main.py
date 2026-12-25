"""FastAPI application for managing products using in-memory storage."""

from itertools import count

from fastapi import FastAPI, HTTPException

from schemas import ProductRequest, ProductResponse

app = FastAPI(title="Product CRUD API")
products = {}
product_ids = count(1)


def find_product(product_id: int):
    """Find a product by ID or raise an HTTP 404 exception."""
    product = products.get(product_id)
    if product is None:
        raise HTTPException(status_code=404, detail="Product not found")
    return product


@app.post("/products", status_code=201, response_model=ProductResponse)
def create_product(data: ProductRequest):
    """Create and store a product with a unique product ID."""
    product = ProductResponse(id=next(product_ids), name=data.name, price=data.price)
    products[product.id] = product
    return product


@app.get("/health")
def health_check():
    """Return the health status of the application."""
    return {"status": "healthy"}


@app.get("/products", response_model=list[ProductResponse])
def get_products():
    """Retrieve all available products."""
    return list(products.values())


@app.get("/products/{product_id}", response_model=ProductResponse)
def get_product(product_id: int):
    """Retrieve a specific product using its product ID."""
    return find_product(product_id)


@app.put("/products/{product_id}", response_model=ProductResponse)
def update_product(product_id: int, data: ProductRequest):
    """Update the name and price of an existing product."""
    product = find_product(product_id)
    product.name = data.name
    product.price = data.price
    return product


@app.delete("/products/{product_id}", status_code=204)
def delete_product(product_id: int):
    """Delete an existing product using its product ID."""
    find_product(product_id)
    del products[product_id]
