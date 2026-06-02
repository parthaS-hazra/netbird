import pytest
from api_objects.jobs_api import JobsAPI
from models.jobs import Job

def parse_response(response):
    try:
        return response.json()
    except Exception:
        return {"error": response.text or f"HTTP {response.status_code}"}

@pytest.mark.integration
class TestJobsAPI:
    
    @pytest.mark.parametrize("peer_id,workload_type,bundle_for,bundle_for_time,log_file_count,anonymize", [
        ("peer-1", "bundle", True, 2, 100, False),
        ("peer-2", "bundle", False, 5, 10, True),
        ("peer-3", "bundle", True, 0, 0, False)
    ])
    def test_create_job_valid(self, jobs_api: JobsAPI, peer_id, workload_type, bundle_for, bundle_for_time, log_file_count, anonymize):
        payload = {
            "workload": {
                "type": workload_type,
                "parameters": {
                    "bundle_for": bundle_for,
                    "bundle_for_time": bundle_for_time,
                    "log_file_count": log_file_count,
                    "anonymize": anonymize
                }
            }
        }
        response = jobs_api.client.post(f"api/peers/{peer_id}/jobs", json=payload)
        assert response.status_code != 401, (
            f"Authentication failed (401). Check NETBIRD_API_TOKEN in .env. "
            f"Peer={peer_id}, WorkloadType={workload_type}"
        )
        resp_json = parse_response(response)
        
        if response.status_code in [200, 201]:
            assert "id" in resp_json
            assert resp_json.get("workload", {}).get("type") == workload_type
            params = resp_json.get("workload", {}).get("parameters", {})
            assert params.get("bundle_for") == bundle_for
            assert params.get("bundle_for_time") == bundle_for_time
            assert params.get("log_file_count") == log_file_count
            assert params.get("anonymize") == anonymize
            Job.model_validate(resp_json)
        else:
            assert "message" in resp_json or "error" in resp_json or "detail" in resp_json

    @pytest.mark.parametrize("payload", [
        {"workload": {"type": "unknown_type", "parameters": {}}}, # Invalid workload type
        {"workload": {"type": "bundle"}}, # Missing parameters
        {"workload": {"parameters": {"bundle_for": True, "bundle_for_time": 1, "log_file_count": 10, "anonymize": False}}}, # Missing type
        {"workload": {"type": "bundle", "parameters": {"bundle_for": "notabool", "bundle_for_time": "str", "log_file_count": "str", "anonymize": "str"}}}, # Wrong parameter types
        {"workload": {"type": "bundle", "parameters": {"bundle_for": True}}} # Missing internal parameters
    ])
    def test_create_job_invalid(self, jobs_api: JobsAPI, payload):
        response = jobs_api.client.post("api/peers/peer-invalid/jobs", json=payload)
        resp_json = parse_response(response)
        assert "message" in resp_json or "error" in resp_json or "detail" in resp_json

    @pytest.mark.parametrize("peer_id", ["valid-peer", "non-existent-peer", "12345"])
    def test_list_jobs(self, jobs_api: JobsAPI, peer_id):
        response = jobs_api.client.get(f"api/peers/{peer_id}/jobs")
        assert response.status_code != 401, (
            f"Authentication failed (401). Check NETBIRD_API_TOKEN in .env. "
            f"Peer={peer_id}"
        )
        resp_json = parse_response(response)
        
        if response.status_code == 200:
            assert isinstance(resp_json, list)
            for item in resp_json:
                assert "id" in item
                assert "status" in item
                Job.model_validate(item)
        else:
            assert "message" in resp_json or "error" in resp_json

    @pytest.mark.parametrize("peer_id,job_id", [
        ("peer-1", "job-1"),
        ("invalid", "invalid"),
        ("123", "123")
    ])
    def test_get_job(self, jobs_api: JobsAPI, peer_id, job_id):
        response = jobs_api.get_job(peer_id, job_id)
        assert response.status_code != 401, (
            f"Authentication failed (401). Check NETBIRD_API_TOKEN in .env. "
            f"Peer={peer_id}, Job={job_id}"
        )
        resp_json = parse_response(response)
        
        if response.status_code == 200:
            assert resp_json.get("id") == job_id
            Job.model_validate(resp_json)
        else:
            assert "message" in resp_json or "error" in resp_json
