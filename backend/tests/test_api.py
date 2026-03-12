"""Integration tests for API routes."""

import io


class TestHealthEndpoint:
    def test_health(self, client):
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json()["status"] == "ok"


class TestUploadEndpoint:
    def test_parse_json_file(self, client):
        content = b'[{"name": "rule1"}, {"name": "rule2"}]'
        response = client.post(
            "/api/upload/parse",
            files={"file": ("rules.json", io.BytesIO(content), "application/json")},
        )
        assert response.status_code == 200
        data = response.json()
        assert data["rules_found"] == 2

    def test_parse_unsupported_file(self, client):
        response = client.post(
            "/api/upload/parse",
            files={"file": ("rules.txt", io.BytesIO(b"data"), "text/plain")},
        )
        assert response.status_code == 400

    def test_parse_multiple_files(self, client):
        files = [
            ("files", ("a.json", io.BytesIO(b'[{"name": "r1"}]'), "application/json")),
            ("files", ("b.json", io.BytesIO(b'[{"name": "r2"}]'), "application/json")),
        ]
        response = client.post("/api/upload/parse-multiple", files=files)
        assert response.status_code == 200
        data = response.json()
        assert data["total_rules"] == 2

    def test_oversized_file_rejected(self, client):
        # 11 MB of data
        content = b"x" * (11 * 1024 * 1024)
        response = client.post(
            "/api/upload/parse",
            files={"file": ("big.json", io.BytesIO(content), "application/json")},
        )
        assert response.status_code == 413


class TestReleaseEndpoints:
    def _prepare_release(self, client):
        content = b'[{"name": "detect_trojan", "severity": "high"}]'
        return client.post(
            "/api/releases/prepare",
            files=[("files", ("rules.json", io.BytesIO(content), "application/json"))],
            data={
                "release_type": "sprint",
                "description": "Test release",
                "selected_rules": "",
            },
        )

    def test_prepare_release(self, client):
        response = self._prepare_release(client)
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "pending_publish"
        assert data["version"] == "1.0.0"
        assert data["release_type"] == "sprint"
        assert len(data["items"]) == 1
        assert data["suggested_commit_message"] is not None
        assert data["git_instructions"] is not None
        # created_by should be from authenticated user
        assert data["created_by"] == "test_admin"

    def test_prepare_release_invalid_type(self, client):
        content = b'[{"name": "r1"}]'
        response = client.post(
            "/api/releases/prepare",
            files=[("files", ("r.json", io.BytesIO(content), "application/json"))],
            data={"release_type": "invalid"},
        )
        assert response.status_code == 400

    def test_get_release(self, client):
        prep = self._prepare_release(client)
        release_id = prep.json()["id"]

        response = client.get(f"/api/releases/{release_id}")
        assert response.status_code == 200
        assert response.json()["id"] == release_id

    def test_get_release_not_found(self, client):
        response = client.get("/api/releases/999")
        assert response.status_code == 404

    def test_list_releases(self, client):
        self._prepare_release(client)
        response = client.get("/api/releases/")
        assert response.status_code == 200
        data = response.json()
        assert len(data) >= 1

    def test_confirm_publish(self, client):
        prep = self._prepare_release(client)
        release_id = prep.json()["id"]

        response = client.post(
            f"/api/releases/{release_id}/confirm",
            json={"commit_hash": "abcdef0123456789"},
        )
        assert response.status_code == 200
        data = response.json()
        assert data["verified"] is True
        assert data["commit_hash"] == "abcdef0123456789"

        # Verify release is now published
        release = client.get(f"/api/releases/{release_id}").json()
        assert release["status"] == "published"
        assert release["publish_confirmation"] is not None
        # confirmed_by should be from authenticated user, not request body
        assert release["publish_confirmation"]["confirmed_by"] == "test_admin"

    def test_confirm_invalid_hash(self, client):
        prep = self._prepare_release(client)
        release_id = prep.json()["id"]

        response = client.post(
            f"/api/releases/{release_id}/confirm",
            json={"commit_hash": "XYZ"},
        )
        assert response.status_code == 422  # Pydantic validation

    def test_double_confirm_rejected(self, client):
        prep = self._prepare_release(client)
        release_id = prep.json()["id"]

        client.post(
            f"/api/releases/{release_id}/confirm",
            json={"commit_hash": "abcdef0123456789"},
        )
        response = client.post(
            f"/api/releases/{release_id}/confirm",
            json={"commit_hash": "1234567890abcdef"},
        )
        assert response.status_code == 400

    def test_commit_message_endpoint(self, client):
        prep = self._prepare_release(client)
        release_id = prep.json()["id"]

        response = client.get(f"/api/releases/{release_id}/commit-message")
        assert response.status_code == 200
        assert "Sprint Release" in response.json()["message"]

    def test_git_instructions_endpoint(self, client):
        prep = self._prepare_release(client)
        release_id = prep.json()["id"]

        response = client.get(f"/api/releases/{release_id}/git-instructions")
        assert response.status_code == 200
        steps = response.json()["steps"]
        assert any("git commit" in s for s in steps)
        assert any("does NOT" in s for s in steps)


class TestCompareEndpoint:
    def _make_release(self, client, rules_json: bytes, release_type="sprint"):
        return client.post(
            "/api/releases/prepare",
            files=[("files", ("r.json", io.BytesIO(rules_json), "application/json"))],
            data={"release_type": release_type},
        )

    def test_compare_two_releases(self, client):
        r1 = self._make_release(client, b'[{"name": "ruleA"}]')
        # Confirm first release so second can diff against it
        r1_id = r1.json()["id"]
        client.post(
            f"/api/releases/{r1_id}/confirm",
            json={"commit_hash": "abcdef0"},
        )

        r2 = self._make_release(client, b'[{"name": "ruleA"}, {"name": "ruleB"}]')
        r2_id = r2.json()["id"]

        response = client.get(f"/api/compare/{r1_id}/{r2_id}")
        assert response.status_code == 200
        data = response.json()
        assert "summary" in data

    def test_compare_not_found(self, client):
        response = client.get("/api/compare/999/998")
        assert response.status_code == 404


class TestHistoryEndpoint:
    def test_release_history(self, client):
        response = client.get("/api/history/releases?months=6")
        assert response.status_code == 200
        assert isinstance(response.json(), list)

    def test_audit_log(self, client):
        response = client.get("/api/history/audit")
        assert response.status_code == 200
        assert isinstance(response.json(), list)


class TestAdminEndpoints:
    def test_create_and_list_engine(self, client):
        response = client.post("/api/admin/engines", json={"name": "TestEngine", "description": "test"})
        assert response.status_code == 200
        assert response.json()["name"] == "TestEngine"

        response = client.get("/api/admin/engines")
        assert response.status_code == 200
        assert len(response.json()) >= 1

    def test_create_and_list_repository(self, client):
        response = client.post("/api/admin/repositories", json={"name": "test-repo"})
        assert response.status_code == 200

        response = client.get("/api/admin/repositories")
        assert response.status_code == 200
        assert len(response.json()) >= 1
