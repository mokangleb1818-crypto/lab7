import pytest
from fastapi.testclient import TestClient

from app.main import app, get_repository
from app.repository import ItemRepository


@pytest.fixture
def client(tmp_path):
    repository = ItemRepository(str(tmp_path / "test.db"))
    app.dependency_overrides[get_repository] = lambda: repository
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()
