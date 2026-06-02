import requests
from clients.base_client import BaseClient
from models.event_streaming import CreateIntegrationRequest, UpdateIntegrationRequest

class EventStreamingAPI:
    """
    API Object Model for /api/event-streaming
    """
    def __init__(self, client: BaseClient):
        self.client = client
        self.base_endpoint = "api/event-streaming"

    def create_integration(self, payload: CreateIntegrationRequest) -> requests.Response:
        return self.client.post(self.base_endpoint, json=payload.model_dump(exclude_none=True))

    def list_integrations(self) -> requests.Response:
        return self.client.get(self.base_endpoint)

    def get_integration(self, integration_id: int) -> requests.Response:
        return self.client.get(f"{self.base_endpoint}/{integration_id}")

    def update_integration(self, integration_id: int, payload: UpdateIntegrationRequest) -> requests.Response:
        return self.client.put(f"{self.base_endpoint}/{integration_id}", json=payload.model_dump(exclude_none=True))

    def delete_integration(self, integration_id: int) -> requests.Response:
        return self.client.delete(f"{self.base_endpoint}/{integration_id}")
