import requests
from clients.base_client import BaseClient
from models.instance import SetupInstanceRequest

class InstanceAPI:
    """
    API Object Model for /api/instance and /api/setup
    """
    def __init__(self, client: BaseClient):
        self.client = client

    def get_status(self) -> requests.Response:
        return self.client.get("api/instance")

    def get_version_info(self) -> requests.Response:
        return self.client.get("api/instance/version")

    def setup_instance(self, payload: SetupInstanceRequest) -> requests.Response:
        return self.client.post("api/setup", json=payload.model_dump(exclude_none=True))
