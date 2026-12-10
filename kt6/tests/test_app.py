import os

os.environ.update(DATABASE_URL="sqlite:///./test.db", CELERY_EAGER="true", RATE_LIMIT_ENABLED="false")

import pytest
from fastapi.testclient import TestClient

from app.database import Base, engine
from app.main import app


@pytest.fixture()
def client():
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    return TestClient(app)


def auth(client, email):
    client.post("/auth/register", json={"email": email, "password": "secret1"})
    r = client.post("/auth/login", data={"username": email, "password": "secret1"})
    return {"Authorization": f"Bearer {r.json()['access_token']}"}


def test_register_and_login(client):
    h = auth(client, "a@a.com")
    me = client.get("/auth/me", headers=h).json()
    assert me["email"] == "a@a.com" and me["role"] == "admin"  # first user = admin


def test_wrong_password(client):
    client.post("/auth/register", json={"email": "a@a.com", "password": "secret1"})
    r = client.post("/auth/login", data={"username": "a@a.com", "password": "bad"})
    assert r.status_code == 401


def test_protected_without_token(client):
    assert client.get("/projects").status_code == 401


def test_project_todo_flow(client):
    h = auth(client, "a@a.com")
    pid = client.post("/projects", json={"title": "P"}, headers=h).json()["id"]
    t = client.post("/todos", json={"title": "T", "project_id": pid}, headers=h)  # runs Celery task
    assert t.status_code == 201
    assert client.patch(f"/todos/{t.json()['id']}/toggle", headers=h).json()["done"] is True
    assert len(client.get(f"/todos?project_id={pid}", headers=h).json()) == 1


def test_rbac_delete_only_admin(client):
    admin = auth(client, "admin@a.com")
    user = auth(client, "user@a.com")
    pid = client.post("/projects", json={"title": "P"}, headers=user).json()["id"]
    assert client.delete(f"/projects/{pid}", headers=user).status_code == 403
    assert client.delete(f"/projects/{pid}", headers=admin).status_code == 204


def test_celery_task():
    from app.tasks import notify_todo_created
    assert "created" in notify_todo_created.apply(args=(1, "x")).get()


def test_duplicate_email(client):
    body = {"email": "d@d.com", "password": "secret1"}
    assert client.post("/auth/register", json=body).status_code == 201
    assert client.post("/auth/register", json=body).status_code == 409


def test_too_long_password_rejected(client):
    r = client.post("/auth/register", json={"email": "l@l.com", "password": "x" * 100})
    assert r.status_code == 422
