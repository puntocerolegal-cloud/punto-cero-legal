"""
Tests for Enterprise Persistence + Audit Log routes.
Requires a running server at http://127.0.0.1:8000
"""
import requests
import pytest


# ═══ ENTERPRISE PERSISTENCE CRUD ═══

class TestEnterprisePersistence:

    def test_create_resource_as_firm_owner(self, api, firm_owner_headers, firm_id):
        r = requests.post(f"{api}/enterprise/resources", json={
            "resource_type": "workflows",
            "firm_id": firm_id,
            "data": {"name": "Test Workflow", "nodes": [], "connections": []},
        }, headers=firm_owner_headers, timeout=10)
        assert r.status_code == 201
        body = r.json()
        assert body["ok"] is True
        assert body["resource"]["resource_type"] == "workflows"
        assert body["resource"]["firm_id"] == firm_id

    def test_create_resource_forbidden_for_lawyer(self, api, lawyer_headers, firm_id):
        r = requests.post(f"{api}/enterprise/resources", json={
            "resource_type": "workflows",
            "firm_id": firm_id,
            "data": {"name": "Blocked"},
        }, headers=lawyer_headers, timeout=10)
        assert r.status_code == 403

    def test_list_resources(self, api, firm_owner_headers):
        r = requests.get(f"{api}/enterprise/resources/workflows", headers=firm_owner_headers, timeout=10)
        assert r.status_code == 200
        body = r.json()
        assert body["ok"] is True
        assert isinstance(body["items"], list)
        assert body["total"] >= 0

    def test_create_and_get_resource(self, api, firm_owner_headers, firm_id):
        create = requests.post(f"{api}/enterprise/resources", json={
            "resource_type": "scheduler",
            "firm_id": firm_id,
            "data": {"task": "daily_report", "cron": "0 9 * * *"},
        }, headers=firm_owner_headers, timeout=10)
        assert create.status_code == 201
        resource_id = create.json()["resource"]["id"]

        get = requests.get(f"{api}/enterprise/resources/scheduler/{resource_id}", headers=firm_owner_headers, timeout=10)
        assert get.status_code == 200
        assert get.json()["resource"]["data"]["task"] == "daily_report"

    def test_update_resource(self, api, firm_owner_headers, firm_id):
        create = requests.post(f"{api}/enterprise/resources", json={
            "resource_type": "governance",
            "firm_id": firm_id,
            "data": {"policy": "data_retention", "days": 30},
        }, headers=firm_owner_headers, timeout=10)
        resource_id = create.json()["resource"]["id"]

        update = requests.put(f"{api}/enterprise/resources/governance/{resource_id}", json={
            "data": {"policy": "data_retention", "days": 90},
        }, headers=firm_owner_headers, timeout=10)
        assert update.status_code == 200
        assert update.json()["resource"]["data"]["days"] == 90

    def test_delete_resource(self, api, firm_owner_headers, firm_id):
        create = requests.post(f"{api}/enterprise/resources", json={
            "resource_type": "notifications",
            "firm_id": firm_id,
            "data": {"temp": True},
        }, headers=firm_owner_headers, timeout=10)
        resource_id = create.json()["resource"]["id"]

        delete = requests.delete(f"{api}/enterprise/resources/notifications/{resource_id}", headers=firm_owner_headers, timeout=10)
        assert delete.status_code == 200
        assert delete.json()["deleted"] is True

        get = requests.get(f"{api}/enterprise/resources/notifications/{resource_id}", headers=firm_owner_headers, timeout=10)
        assert get.status_code == 404

    def test_create_resource_validation_error(self, api, firm_owner_headers, firm_id):
        r = requests.post(f"{api}/enterprise/resources", json={
            "resource_type": "",
            "firm_id": firm_id,
        }, headers=firm_owner_headers, timeout=10)
        assert r.status_code == 422


# ═══ AUDIT LOG ═══

class TestAuditLog:

    def test_get_audit_logs_as_firm_owner(self, api, firm_owner_headers):
        r = requests.get(f"{api}/audit/logs", headers=firm_owner_headers, timeout=10)
        assert r.status_code == 200
        body = r.json()
        assert body["ok"] is True
        assert isinstance(body["logs"], list)

    def test_get_audit_logs_forbidden_for_lawyer(self, api, lawyer_headers):
        r = requests.get(f"{api}/audit/logs", headers=lawyer_headers, timeout=10)
        assert r.status_code == 403

    def test_get_audit_stats(self, api, firm_owner_headers):
        r = requests.get(f"{api}/audit/stats", headers=firm_owner_headers, timeout=10)
        assert r.status_code == 200
        body = r.json()
        assert body["ok"] is True
        assert "stats" in body

    def test_get_activity_timeline(self, api, firm_owner_headers):
        r = requests.get(f"{api}/audit/timeline/case/fake_case_id", headers=firm_owner_headers, timeout=10)
        assert r.status_code == 200
        body = r.json()
        assert body["ok"] is True
        assert isinstance(body["timeline"], list)

    def test_audit_logs_pagination(self, api, firm_owner_headers):
        r = requests.get(f"{api}/audit/logs?limit=5&offset=0", headers=firm_owner_headers, timeout=10)
        assert r.status_code == 200
        assert len(r.json()["logs"]) <= 5

    def test_audit_logs_filter_by_action(self, api, firm_owner_headers):
        r = requests.get(f"{api}/audit/logs?action=login", headers=firm_owner_headers, timeout=10)
        assert r.status_code == 200


# ═══ MULTI-TENANT ISOLATION ═══

class TestMultiTenantIsolation:

    def test_firm_owner_cannot_access_other_firm_resources(self, api, firm_owner_headers):
        r = requests.get(f"{api}/enterprise/resources/workflows?firm_id=OTHER_FIRM_999", headers=firm_owner_headers, timeout=10)
        assert r.status_code == 403

    def test_resource_type_normalized(self, api, firm_owner_headers, firm_id):
        r = requests.post(f"{api}/enterprise/resources", json={
            "resource_type": "  WORKFLOWS  ",
            "firm_id": firm_id,
            "data": {"test": "normalization"},
        }, headers=firm_owner_headers, timeout=10)
        assert r.status_code == 201
        assert r.json()["resource"]["resource_type"] == "workflows"
