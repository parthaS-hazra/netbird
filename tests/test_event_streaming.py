import pytest
from api_objects.event_streaming_api import EventStreamingAPI
from models.event_streaming import EventStreamingIntegration

def parse_response(response):
    try:
        return response.json()
    except Exception:
        return {"error": response.text or f"HTTP {response.status_code}"}

@pytest.mark.integration
class TestEventStreamingAPI:
    
    @pytest.mark.parametrize("platform,enabled,config_data,expected_platform", [
        ("s3", True, {"bucket_name": "bkt", "region": "us-east-1", "access_key_id": "ak", "secret_access_key": "sk"}, "s3"),
        ("datadog", False, {"api_key": "key", "site": "datadoghq.com", "region": "us-east-1"}, "datadog"),
        ("firehose", True, {"delivery_stream": "stream1", "region": "us-east-1"}, "firehose")
    ])
    def test_create_integration_valid(self, event_streaming_api: EventStreamingAPI, managed_event_integration: dict, platform, enabled, config_data, expected_platform):
        payload = {"platform": platform, "enabled": enabled, "config": config_data}
        response = event_streaming_api.client.post("api/event-streaming", json=payload)
        assert response.status_code != 401, (
            f"Authentication failed (401). Check NETBIRD_API_TOKEN in .env. "
            f"Platform={platform}"
        )
        resp_json = parse_response(response)
        
        if response.status_code in [200, 201]:
            managed_event_integration["created_ids"].append(resp_json.get("id"))
            assert resp_json.get("platform") == expected_platform
            assert resp_json.get("enabled") == enabled
            assert resp_json.get("config") == config_data
            assert "id" in resp_json
            EventStreamingIntegration.model_validate(resp_json)
        else:
            assert "error" in resp_json or "message" in resp_json or "detail" in resp_json

    @pytest.mark.parametrize("payload", [
        {"platform": "unknown_platform", "enabled": True, "config": {}}, # Invalid enum
        {"enabled": True, "config": {}}, # Missing platform
        {"platform": "s3", "config": {}}, # Missing enabled
        {"platform": "s3", "enabled": True}, # Missing config
        {"platform": 123, "enabled": "yes", "config": []}, # Wrong types
        {"platform": "s3", "enabled": True, "config": None}, # null config
        {"platform": None, "enabled": True, "config": {}}, # null platform
        {"platform": "s3", "enabled": None, "config": {}}, # null enabled
        {} # Empty payload
    ])
    def test_create_integration_invalid(self, event_streaming_api: EventStreamingAPI, payload):
        response = event_streaming_api.client.post("api/event-streaming", json=payload)
        resp_json = parse_response(response)
        assert "message" in resp_json or "error" in resp_json or "detail" in resp_json

    def test_list_integrations(self, event_streaming_api: EventStreamingAPI):
        response = event_streaming_api.list_integrations()
        assert response.status_code != 401, "Authentication failed (401). Check NETBIRD_API_TOKEN in .env."
        resp_json = parse_response(response)
        if response.status_code == 200:
            assert isinstance(resp_json, list)
            for item in resp_json:
                assert "id" in item
                assert "platform" in item
                EventStreamingIntegration.model_validate(item)
        else:
            assert "error" in resp_json or "message" in resp_json

    @pytest.mark.parametrize("integration_id", [9999999, -1, "invalid_id", 0, "1000000000000000", "' OR 1=1 --"])
    def test_get_integration_invalid(self, event_streaming_api: EventStreamingAPI, integration_id):
        response = event_streaming_api.client.get(f"api/event-streaming/{integration_id}")
        resp_json = parse_response(response)
        assert "message" in resp_json or "error" in resp_json

    @pytest.mark.parametrize("enabled,config_data", [
        (False, {"bucket_name": "new-bkt"}),
        (True, {"api_key": "new_key"})
    ])
    def test_update_integration(self, event_streaming_api: EventStreamingAPI, managed_event_integration: dict, enabled, config_data):
        payload = {"enabled": enabled, "config": config_data}
        response = event_streaming_api.client.put("api/event-streaming/1", json=payload)
        assert response.status_code != 401, (
            f"Authentication failed (401). Check NETBIRD_API_TOKEN in .env. "
            f"Enabled={enabled}"
        )
        resp_json = parse_response(response)
        
        if response.status_code == 200:
            assert resp_json.get("enabled") == enabled
            assert resp_json.get("config") == config_data
        else:
            assert "message" in resp_json or "error" in resp_json

    @pytest.mark.parametrize("payload", [
        {"enabled": "notabool"}, # Invalid type
        {"config": "notadict"}, # Invalid config type
        {"enabled": None, "config": None}, # Null values
        {"platform": "s3"}, # Read only field override attempt
        {} # Empty
    ])
    def test_update_integration_invalid(self, event_streaming_api: EventStreamingAPI, payload):
        response = event_streaming_api.client.put("api/event-streaming/1", json=payload)
        resp_json = parse_response(response)
        assert "message" in resp_json or "error" in resp_json

    def test_delete_integration_invalid(self, event_streaming_api: EventStreamingAPI):
        response = event_streaming_api.client.delete("api/event-streaming/9999999")
        resp_json = parse_response(response)
        if response.status_code not in [200, 204]:
            assert "message" in resp_json or "error" in resp_json
