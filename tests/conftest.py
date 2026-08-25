import os
import sys
import tempfile

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import create_app  # noqa: E402
from app.config import TestConfig  # noqa: E402
from app.db import init_db  # noqa: E402


@pytest.fixture
def app():
    handle, path = tempfile.mkstemp(suffix=".db")

    class Config(TestConfig):
        DATABASE = path

    application = create_app(Config)
    with application.app_context():
        init_db(with_seed=True)

    yield application

    os.close(handle)
    os.unlink(path)


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def ctx(app):
    """App context so service functions can use get_db() directly."""
    with app.app_context():
        yield


@pytest.fixture
def logged_in(client):
    client.post("/auth/login", data={"username": "demo", "password": "demo1234"})
    return client


@pytest.fixture
def product_payload():
    return {
        "sku": "TS-9001",
        "name": "Test widget",
        "description": "created by the test suite",
        "unit_price": "19.99",
        "quantity": "10",
        "reorder_level": "3",
        "category_id": "1",
        "supplier_id": "1",
    }
