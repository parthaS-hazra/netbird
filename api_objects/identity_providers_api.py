import requests
from clients.base_client import BaseClient
from models.identity_providers import CreateIdentityProviderRequest, UpdateIdentityProviderRequest

class IdentityProvidersAPI:
    """
    API Object Model for /api/identity-providers
    """
    def __init__(self, client: BaseClient):
        self.client = client
        self.base_endpoint = "api/identity-providers"

    def list_identity_providers(self) -> requests.Response:
        return self.client.get(self.base_endpoint)

    def create_identity_provider(self, payload: CreateIdentityProviderRequest) -> requests.Response:
        return self.client.post(self.base_endpoint, json=payload.model_dump(exclude_none=True))

    def get_identity_provider(self, idp_id: str) -> requests.Response:
        return self.client.get(f"{self.base_endpoint}/{idp_id}")

    def update_identity_provider(self, idp_id: str, payload: UpdateIdentityProviderRequest) -> requests.Response:
        return self.client.put(f"{self.base_endpoint}/{idp_id}", json=payload.model_dump(exclude_none=True))

    def delete_identity_provider(self, idp_id: str) -> requests.Response:
        return self.client.delete(f"{self.base_endpoint}/{idp_id}")
