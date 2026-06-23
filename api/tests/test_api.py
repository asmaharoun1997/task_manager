"""Tests de l'API. On force une base SQLite temporaire pour ne pas
dépendre de PostgreSQL (utile en CI)."""
import os
import tempfile

import pytest

# Doit être défini AVANT d'importer l'application.
_db_fd, _db_path = tempfile.mkstemp(suffix=".db")
os.environ["DATABASE_URL"] = f"sqlite:///{_db_path}"

from app import create_app  # noqa: E402
from app.models import db  # noqa: E402


@pytest.fixture
def client():
    app = create_app()
    app.config["TESTING"] = True
    with app.app_context():
        db.drop_all()
        db.create_all()
    with app.test_client() as c:
        yield c


def test_health(client):
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.get_json()["status"] == "ok"


def test_create_and_list_task(client):
    resp = client.post("/tasks", json={"title": "Apprendre Docker Compose"})
    assert resp.status_code == 201
    body = resp.get_json()
    assert body["title"] == "Apprendre Docker Compose"
    assert body["done"] is False

    resp = client.get("/tasks")
    assert resp.status_code == 200
    assert len(resp.get_json()) == 1


def test_create_requires_title(client):
    resp = client.post("/tasks", json={})
    assert resp.status_code == 400


def test_update_and_delete_task(client):
    resp = client.post("/tasks", json={"title": "temporaire"})
    task_id = resp.get_json()["id"]

    resp = client.put(f"/tasks/{task_id}", json={"done": True})
    assert resp.status_code == 200
    assert resp.get_json()["done"] is True

    resp = client.delete(f"/tasks/{task_id}")
    assert resp.status_code == 204

    resp = client.get(f"/tasks/{task_id}")
    assert resp.status_code == 404
