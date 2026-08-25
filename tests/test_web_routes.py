"""End-to-end-ish checks through the Flask test client."""


def test_dashboard_requires_login(client):
    response = client.get("/")
    assert response.status_code == 302
    assert "/auth/login" in response.headers["Location"]


def test_login_with_wrong_password_shows_message(client):
    response = client.post(
        "/auth/login", data={"username": "demo", "password": "nope"}, follow_redirects=True
    )
    assert b"Wrong username or password." in response.data


def test_dashboard_shows_totals_after_login(logged_in):
    response = logged_in.get("/")
    assert response.status_code == 200
    assert b"stock value" in response.data


def test_create_product_through_the_form(logged_in, product_payload):
    response = logged_in.post("/products/new", data=product_payload, follow_redirects=True)
    assert response.status_code == 200
    assert b"Product created." in response.data
    assert b"TS-9001" in response.data


def test_form_error_is_shown_and_input_is_kept(logged_in, product_payload):
    product_payload["sku"] = "oops"
    response = logged_in.post("/products/new", data=product_payload, follow_redirects=True)

    assert b"SKU must look like AB-1234." in response.data
    assert b"Test widget" in response.data  # the typed name is still in the form


def test_api_search_returns_json(logged_in):
    response = logged_in.get("/api/products?q=monitor")
    body = response.get_json()

    assert response.status_code == 200
    assert body["count"] == 2
    assert all("Monitor" in item["name"] for item in body["results"])


def test_api_stock_adjust_returns_new_quantity(logged_in):
    listing = logged_in.get("/api/products?q=SSD").get_json()
    product = listing["results"][0]

    response = logged_in.post(
        f"/api/products/{product['id']}/stock",
        json={"change": -1, "reason": "Sale"},
    )

    assert response.status_code == 200
    assert response.get_json()["quantity"] == product["quantity"] - 1


def test_api_rejects_too_large_removal_with_400(logged_in):
    listing = logged_in.get("/api/products?q=MN-2002").get_json()
    product = listing["results"][0]

    response = logged_in.post(
        f"/api/products/{product['id']}/stock",
        json={"change": -99, "reason": "Sale"},
    )

    assert response.status_code == 400
    assert "cannot remove" in response.get_json()["error"]


def test_api_requires_login(client):
    response = client.get("/api/products")
    assert response.status_code == 302


def test_unknown_product_page_redirects_with_message(logged_in):
    response = logged_in.get("/products/12345", follow_redirects=True)
    assert b"does not exist" in response.data
