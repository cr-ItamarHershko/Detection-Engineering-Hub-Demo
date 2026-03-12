"""Tests for authentication and RBAC."""

import io

from app.models.models import UserRole
from app.services.auth import (
    hash_password,
    verify_password,
    create_access_token,
    decode_access_token,
)


class TestPasswordHashing:
    def test_hash_and_verify(self):
        hashed = hash_password("my_password")
        assert verify_password("my_password", hashed)
        assert not verify_password("wrong_password", hashed)

    def test_hash_is_not_plaintext(self):
        hashed = hash_password("secret")
        assert hashed != "secret"
        assert len(hashed) > 20


class TestJWT:
    def test_create_and_decode(self):
        token = create_access_token(1, "testuser", "admin")
        payload = decode_access_token(token)
        assert payload is not None
        assert payload["sub"] == "1"
        assert payload["username"] == "testuser"
        assert payload["role"] == "admin"

    def test_invalid_token(self):
        payload = decode_access_token("not.a.real.token")
        assert payload is None

    def test_empty_token(self):
        payload = decode_access_token("")
        assert payload is None


class TestAuthEndpoints:
    def test_register_and_login(self, client, db_session):
        # Register
        response = client.post("/api/auth/register", json={
            "username": "newuser",
            "email": "newuser@example.com",
            "password": "password123",
            "role": "researcher",
        })
        assert response.status_code == 201
        data = response.json()
        assert data["username"] == "newuser"
        assert data["role"] == "researcher"

        # Login
        response = client.post("/api/auth/login", json={
            "username": "newuser",
            "password": "password123",
        })
        assert response.status_code == 200
        data = response.json()
        assert data["access_token"]
        assert data["username"] == "newuser"
        assert data["role"] == "researcher"

    def test_login_invalid_credentials(self, client):
        response = client.post("/api/auth/login", json={
            "username": "nonexistent",
            "password": "wrong",
        })
        assert response.status_code == 401

    def test_register_duplicate_username(self, client, db_session):
        client.post("/api/auth/register", json={
            "username": "dup_user",
            "email": "dup1@example.com",
            "password": "password123",
        })
        response = client.post("/api/auth/register", json={
            "username": "dup_user",
            "email": "dup2@example.com",
            "password": "password123",
        })
        assert response.status_code == 400
        assert "Username already taken" in response.json()["detail"]

    def test_register_duplicate_email(self, client, db_session):
        client.post("/api/auth/register", json={
            "username": "user_a",
            "email": "same@example.com",
            "password": "password123",
        })
        response = client.post("/api/auth/register", json={
            "username": "user_b",
            "email": "same@example.com",
            "password": "password123",
        })
        assert response.status_code == 400
        assert "Email already registered" in response.json()["detail"]

    def test_me_endpoint(self, client):
        response = client.get("/api/auth/me")
        assert response.status_code == 200
        data = response.json()
        assert data["username"] == "test_admin"
        assert data["role"] == "admin"

    def test_unauthenticated_request_rejected(self, client):
        # Remove auth header
        from fastapi.testclient import TestClient
        from app.main import app
        unauthed = TestClient(app)
        response = unauthed.get("/api/releases/")
        assert response.status_code == 403  # HTTPBearer returns 403 when no header


class TestRBAC:
    """Test role-based access control on protected routes."""

    def test_viewer_can_read_releases(self, auth_client):
        viewer_client = auth_client(UserRole.VIEWER)
        response = viewer_client.get("/api/releases/")
        assert response.status_code == 200

    def test_viewer_cannot_prepare_release(self, auth_client):
        viewer_client = auth_client(UserRole.VIEWER)
        content = b'[{"name": "r1"}]'
        response = viewer_client.post(
            "/api/releases/prepare",
            files=[("files", ("r.json", io.BytesIO(content), "application/json"))],
            data={"release_type": "sprint"},
        )
        assert response.status_code == 403

    def test_researcher_can_prepare_release(self, auth_client):
        researcher_client = auth_client(UserRole.RESEARCHER)
        content = b'[{"name": "r1"}]'
        response = researcher_client.post(
            "/api/releases/prepare",
            files=[("files", ("r.json", io.BytesIO(content), "application/json"))],
            data={"release_type": "sprint"},
        )
        assert response.status_code == 200

    def test_researcher_can_confirm_publish(self, auth_client):
        researcher_client = auth_client(UserRole.RESEARCHER)
        content = b'[{"name": "r1"}]'
        prep = researcher_client.post(
            "/api/releases/prepare",
            files=[("files", ("r.json", io.BytesIO(content), "application/json"))],
            data={"release_type": "sprint"},
        )
        release_id = prep.json()["id"]
        response = researcher_client.post(
            f"/api/releases/{release_id}/confirm",
            json={"commit_hash": "abcdef0123456789"},
        )
        assert response.status_code == 200

    def test_manager_cannot_prepare_release(self, auth_client):
        manager_client = auth_client(UserRole.MANAGER)
        content = b'[{"name": "r1"}]'
        response = manager_client.post(
            "/api/releases/prepare",
            files=[("files", ("r.json", io.BytesIO(content), "application/json"))],
            data={"release_type": "sprint"},
        )
        assert response.status_code == 403

    def test_manager_can_read_releases(self, auth_client):
        manager_client = auth_client(UserRole.MANAGER)
        response = manager_client.get("/api/releases/")
        assert response.status_code == 200

    def test_viewer_cannot_access_admin(self, auth_client):
        viewer_client = auth_client(UserRole.VIEWER)
        response = viewer_client.get("/api/admin/engines")
        assert response.status_code == 403

    def test_researcher_cannot_access_admin(self, auth_client):
        researcher_client = auth_client(UserRole.RESEARCHER)
        response = researcher_client.get("/api/admin/engines")
        assert response.status_code == 403

    def test_admin_can_access_admin(self, auth_client):
        admin_client = auth_client(UserRole.ADMIN)
        response = admin_client.get("/api/admin/engines")
        assert response.status_code == 200

    def test_release_manager_can_prepare(self, auth_client):
        rm_client = auth_client(UserRole.RELEASE_MANAGER)
        content = b'[{"name": "r1"}]'
        response = rm_client.post(
            "/api/releases/prepare",
            files=[("files", ("r.json", io.BytesIO(content), "application/json"))],
            data={"release_type": "sprint"},
        )
        assert response.status_code == 200

    def test_confirmed_by_is_authenticated_user(self, auth_client):
        """Confirm that confirmed_by comes from JWT, not request body."""
        researcher_client = auth_client(UserRole.RESEARCHER)
        content = b'[{"name": "r1"}]'
        prep = researcher_client.post(
            "/api/releases/prepare",
            files=[("files", ("r.json", io.BytesIO(content), "application/json"))],
            data={"release_type": "sprint"},
        )
        release_id = prep.json()["id"]
        researcher_client.post(
            f"/api/releases/{release_id}/confirm",
            json={"commit_hash": "abcdef0123456789"},
        )
        release = researcher_client.get(f"/api/releases/{release_id}").json()
        assert release["publish_confirmation"]["confirmed_by"] == "test_researcher"

    def test_created_by_is_authenticated_user(self, auth_client):
        """Confirm that created_by comes from JWT, not request body."""
        researcher_client = auth_client(UserRole.RESEARCHER)
        content = b'[{"name": "r1"}]'
        prep = researcher_client.post(
            "/api/releases/prepare",
            files=[("files", ("r.json", io.BytesIO(content), "application/json"))],
            data={"release_type": "sprint"},
        )
        assert prep.json()["created_by"] == "test_researcher"
