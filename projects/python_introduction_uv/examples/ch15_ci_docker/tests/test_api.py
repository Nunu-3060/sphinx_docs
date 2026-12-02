"""hello_api のテストである。CI（GitHub Actions）でも実行する。

実行方法::

    uv run pytest
"""

from fastapi.testclient import TestClient

from hello_api import app

client = TestClient(app)


def test_health() -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_hello() -> None:
    response = client.get("/hello/uv")
    assert response.status_code == 200
    assert response.json() == {"message": "Hello, uv!"}
