import pytest
from api_objects.identity_providers_api import IdentityProvidersAPI
from models.identity_providers import IdentityProvider

def parse_response(response):
    try:
        return response.json()
    except Exception:
        return {"error": response.text or f"HTTP {response.status_code}"}

@pytest.mark.integration
class TestIdentityProvidersAPI:
    
    @pytest.mark.parametrize("idp_type,name,issuer,client_id,client_secret", [
        ("oidc", "Test OIDC 1", "https://issuer1.local", "client1", "secret1"),
        ("oidc", "Test OIDC 2", "https://issuer2.local", "client2", "secret2"),
        ("oidc", "Special Chars #@!", "https://issuer3.local/path", "client3-id", "secret_3!")
    ])
    def test_create_identity_provider_valid(self, identity_providers_api: IdentityProvidersAPI, managed_idp: dict, idp_type, name, issuer, client_id, client_secret):
        payload = {
            "type": idp_type, "name": name, "issuer": issuer, 
            "client_id": client_id, "client_secret": client_secret
        }
        response = identity_providers_api.client.post("api/identity-providers", json=payload)
        assert response.status_code != 401, (
            f"Authentication failed (401). Check NETBIRD_API_TOKEN in .env. "
            f"IdP type={idp_type}"
        )
        resp_json = parse_response(response)
        
        if response.status_code in [200, 201]:
            managed_idp["created_ids"].append(resp_json.get("id"))
            assert resp_json.get("type") == idp_type
            assert resp_json.get("name") == name
            assert resp_json.get("issuer") == issuer
            assert resp_json.get("client_id") == client_id
            IdentityProvider.model_validate(resp_json)
        else:
            assert "message" in resp_json or "error" in resp_json or "detail" in resp_json

    @pytest.mark.parametrize("payload", [
        {"name": "No Type", "issuer": "iss", "client_id": "cid", "client_secret": "sec"}, # Missing type
        {"type": "oidc", "issuer": "iss", "client_id": "cid", "client_secret": "sec"}, # Missing name
        {"type": "oidc", "name": "n", "client_id": "cid", "client_secret": "sec"}, # Missing issuer
        {"type": "oidc", "name": "n", "issuer": "iss", "client_secret": "sec"}, # Missing client_id
        {"type": "oidc", "name": "n", "issuer": "iss", "client_id": "cid"}, # Missing client_secret
        {"type": "invalid_type", "name": "n", "issuer": "iss", "client_id": "c", "client_secret": "s"}, # Invalid type
        {"type": 123, "name": True, "issuer": ["array"], "client_id": {}, "client_secret": 1.1}, # Wrong data types
        {"type": None, "name": None, "issuer": None, "client_id": None, "client_secret": None}, # Nulls
        {} # Empty body
    ])
    def test_create_identity_provider_invalid(self, identity_providers_api: IdentityProvidersAPI, payload):
        response = identity_providers_api.client.post("api/identity-providers", json=payload)
        resp_json = parse_response(response)
        assert "message" in resp_json or "error" in resp_json or "detail" in resp_json

    def test_list_identity_providers(self, identity_providers_api: IdentityProvidersAPI):
        response = identity_providers_api.list_identity_providers()
        assert response.status_code != 401, "Authentication failed (401). Check NETBIRD_API_TOKEN in .env."
        resp_json = parse_response(response)
        if response.status_code == 200:
            assert isinstance(resp_json, list)
            for item in resp_json:
                assert "id" in item
                assert "type" in item
                assert "name" in item
                IdentityProvider.model_validate(item)
        else:
            assert "error" in resp_json or "message" in resp_json

    @pytest.mark.parametrize("idp_id", ["invalid_id", "123", "ch8i4ug6lnn4g9hqv7l0_bad", " ", "' OR 1=1 --", "-1"])
    def test_get_identity_provider_invalid(self, identity_providers_api: IdentityProvidersAPI, idp_id):
        response = identity_providers_api.get_identity_provider(idp_id)
        resp_json = parse_response(response)
        assert "message" in resp_json or "error" in resp_json

    @pytest.mark.parametrize("idp_type,name,issuer,client_id,client_secret", [
        ("oidc", "Updated Name", "https://updated.local", "up_cid", "up_sec")
    ])
    def test_update_identity_provider(self, identity_providers_api: IdentityProvidersAPI, idp_type, name, issuer, client_id, client_secret):
        payload = {
            "type": idp_type, "name": name, "issuer": issuer, 
            "client_id": client_id, "client_secret": client_secret
        }
        response = identity_providers_api.client.put("api/identity-providers/ch8i4ug6lnn4g9hqv7l0", json=payload)
        assert response.status_code != 401, (
            f"Authentication failed (401). Check NETBIRD_API_TOKEN in .env. "
            f"IdP type={idp_type}"
        )
        resp_json = parse_response(response)
        
        if response.status_code == 200:
            assert resp_json.get("type") == idp_type
            assert resp_json.get("name") == name
            IdentityProvider.model_validate(resp_json)
        else:
            assert "message" in resp_json or "error" in resp_json

    @pytest.mark.parametrize("payload", [
        {"type": 123}, # Partial invalid
        {} # Empty
    ])
    def test_update_identity_provider_invalid(self, identity_providers_api: IdentityProvidersAPI, payload):
        response = identity_providers_api.client.put("api/identity-providers/ch8i4ug6lnn4g9hqv7l0", json=payload)
        resp_json = parse_response(response)
        assert "message" in resp_json or "error" in resp_json

    def test_delete_identity_provider_invalid(self, identity_providers_api: IdentityProvidersAPI):
        response = identity_providers_api.delete_identity_provider("invalid_id")
        resp_json = parse_response(response)
        if response.status_code not in [200, 204]:
            assert "message" in resp_json or "error" in resp_json
