import pytest
from api_objects.identity_providers_api import IdentityProvidersAPI
from models.identity_providers import (
    CreateIdentityProviderRequest,
    UpdateIdentityProviderRequest,
    IdentityProvider,
    IdentityProviderType
)

@pytest.mark.integration
class TestIdentityProvidersAPI:
    def test_identity_provider_lifecycle(self, identity_providers_api: IdentityProvidersAPI, managed_idp: dict):
        """
        Validates the E2E lifecycle of an Identity Provider.
        Create -> Get -> Update -> List -> Delete
        """
        # 1. Create IdP
        create_payload = CreateIdentityProviderRequest(
            type=IdentityProviderType.OIDC,
            name="Test OIDC Provider",
            issuer="https://test.issuer.local",
            client_id="test_client_123",
            client_secret="secret_abc"
        )
        
        response = identity_providers_api.create_identity_provider(create_payload)
        
        if response.status_code in [200, 201]:
            idp = IdentityProvider.model_validate(response.json())
            
            # Register for cleanup
            managed_idp["created_ids"].append(idp.id)
            
            assert idp.name == "Test OIDC Provider"
            assert idp.type == IdentityProviderType.OIDC
            
            # 2. Get IdP
            get_resp = identity_providers_api.get_identity_provider(idp.id)
            assert get_resp.status_code == 200
            
            get_idp = IdentityProvider.model_validate(get_resp.json())
            assert get_idp.id == idp.id
            
            # 3. Update IdP
            update_payload = UpdateIdentityProviderRequest(
                type=IdentityProviderType.OIDC,
                name="Updated OIDC Provider",
                issuer="https://test.issuer.updated",
                client_id="test_client_updated",
                client_secret="new_secret_abc"
            )
            update_resp = identity_providers_api.update_identity_provider(idp.id, update_payload)
            assert update_resp.status_code == 200
            
            updated_idp = IdentityProvider.model_validate(update_resp.json())
            assert updated_idp.name == "Updated OIDC Provider"
            
            # 4. List IdPs
            list_resp = identity_providers_api.list_identity_providers()
            assert list_resp.status_code == 200
            idps = [IdentityProvider.model_validate(i) for i in list_resp.json()]
            assert any(i.id == idp.id for i in idps)
            
            # 5. Delete IdP explicitly
            del_resp = identity_providers_api.delete_identity_provider(idp.id)
            assert del_resp.status_code in [200, 204]
            managed_idp["created_ids"].remove(idp.id)
