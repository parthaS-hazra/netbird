import pytest
from api_objects.instance_api import InstanceAPI
from models.instance import InstanceStatus, VersionInfo, SetupInstanceResponse

def parse_response(response):
    try:
        return response.json()
    except Exception:
        return {"error": response.text or f"HTTP {response.status_code}"}

@pytest.mark.integration
class TestInstanceAPI:
    
    def test_get_status(self, instance_api: InstanceAPI):
        response = instance_api.get_status()
        assert response.status_code != 401, "Authentication failed (401). Check NETBIRD_API_TOKEN in .env."
        resp_json = parse_response(response)
        if response.status_code == 200:
            assert "setup_required" in resp_json
            assert isinstance(resp_json["setup_required"], bool)
            InstanceStatus.model_validate(resp_json)
        else:
            assert "error" in resp_json or "message" in resp_json

    def test_get_version_info(self, instance_api: InstanceAPI):
        response = instance_api.get_version_info()
        assert response.status_code != 401, "Authentication failed (401). Check NETBIRD_API_TOKEN in .env."
        resp_json = parse_response(response)
        if response.status_code == 200:
            assert "management_current_version" in resp_json
            assert "dashboard_available_version" in resp_json
            assert "management_available_version" in resp_json
            assert "management_update_available" in resp_json
            VersionInfo.model_validate(resp_json)
        else:
            assert "error" in resp_json or "message" in resp_json

    @pytest.mark.parametrize("email,password,name,create_pat,pat_expire_in", [
        ("admin1@example.com", "secure1234", "Admin 1", True, 30),
        ("admin2@example.com", "secure1234", "Admin 2", False, None),
        ("admin3@example.com", "secure1234", "Admin 3", None, None)
    ])
    def test_setup_instance_valid(self, instance_api: InstanceAPI, email, password, name, create_pat, pat_expire_in):
        payload = {"email": email, "password": password, "name": name}
        if create_pat is not None:
            payload["create_pat"] = create_pat
        if pat_expire_in is not None:
            payload["pat_expire_in"] = pat_expire_in
            
        response = instance_api.client.post("api/setup", json=payload)
        assert response.status_code != 401, (
            f"Authentication failed (401). Check NETBIRD_API_TOKEN in .env. "
            f"Email={email}"
        )
        resp_json = parse_response(response)
        
        if response.status_code in [200, 201]:
            assert resp_json.get("email") == email
            assert "user_id" in resp_json
            if create_pat:
                assert "personal_access_token" in resp_json
            SetupInstanceResponse.model_validate(resp_json)
        else:
            assert "message" in resp_json or "error" in resp_json

    @pytest.mark.parametrize("payload", [
        {"email": "invalid_email", "password": "secure1234", "name": "Admin"}, # Invalid email format (backend validation)
        {"email": "admin@example.com", "password": "short", "name": "Admin"}, # Password < 8
        {"password": "secure1234", "name": "Admin"}, # Missing email
        {"email": "admin@example.com", "name": "Admin"}, # Missing password
        {"email": "admin@example.com", "password": "secure1234"}, # Missing name
        {"email": 123, "password": True, "name": []}, # Wrong types
        {"email": "admin@example.com", "password": "secure1234", "name": "Admin", "create_pat": True, "pat_expire_in": 400}, # pat_expire_in > 365
        {"email": "admin@example.com", "password": "secure1234", "name": "Admin", "create_pat": True, "pat_expire_in": 0} # pat_expire_in < 1
    ])
    def test_setup_instance_invalid(self, instance_api: InstanceAPI, payload):
        response = instance_api.client.post("api/setup", json=payload)
        resp_json = parse_response(response)
        assert "message" in resp_json or "error" in resp_json or "detail" in resp_json
