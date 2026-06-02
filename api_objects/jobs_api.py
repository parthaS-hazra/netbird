import requests
from clients.base_client import BaseClient
from models.jobs import CreateJobRequest

class JobsAPI:
    """
    API Object Model for /api/peers/{peerId}/jobs
    """
    def __init__(self, client: BaseClient):
        self.client = client
        
    def _endpoint(self, peer_id: str) -> str:
        return f"api/peers/{peer_id}/jobs"

    def list_jobs(self, peer_id: str) -> requests.Response:
        return self.client.get(self._endpoint(peer_id))

    def create_job(self, peer_id: str, payload: CreateJobRequest) -> requests.Response:
        return self.client.post(self._endpoint(peer_id), json=payload.model_dump(exclude_none=True))

    def get_job(self, peer_id: str, job_id: str) -> requests.Response:
        return self.client.get(f"{self._endpoint(peer_id)}/{job_id}")
