import pytest
from fastapi.testclient import TestClient

from principal import crear_app


@pytest.fixture
def cliente() -> TestClient:
    return TestClient(crear_app(), raise_server_exceptions=False)
