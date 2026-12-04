import pytest
from fastapi.testclient import TestClient

from app.module.app_module import app, register_all_blueprints

register_all_blueprints(app)


@pytest.fixture(scope="module")
def client():
    with TestClient(app) as client:
        yield client
