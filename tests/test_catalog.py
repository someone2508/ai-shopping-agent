from catalog import PRODUCTS

def test_catalog_has_unique_ids():
    ids = [p["id"] for p in PRODUCTS]
    assert len(ids) == len(set(ids))

def test_catalog_has_required_fields():
    required = {"id", "name", "brand", "price", "rating", "ram_gb", "storage_gb", "processor"}
    for product in PRODUCTS:
        assert required.issubset(product.keys())

def test_expected_laptop_request_has_matching_results():
    matches = [
        p for p in PRODUCTS
        if p["category"] == "Laptop"
        and p["price"] <= 70000
        and p["ram_gb"] >= 16
        and p["storage_gb"] >= 512
        and p["rating"] >= 4.0
    ]
    assert len(matches) >= 3
