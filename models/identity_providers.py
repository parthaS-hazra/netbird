from pydantic import Field
from models.common import BaseApiModel

class IdentityProviderType(str):
    """Constants for Identity Provider Types (e.g. oidc)"""
    OIDC = "oidc"

class CreateIdentityProviderRequest(BaseApiModel):
    type: str = Field(..., description="Type of identity provider")
    name: str = Field(..., description="Human-readable name for the identity provider")
    issuer: str = Field(..., description="OIDC issuer URL")
    client_id: str = Field(..., description="OAuth2 client ID")
    client_secret: str = Field(..., description="OAuth2 client secret")

class UpdateIdentityProviderRequest(BaseApiModel):
    type: str
    name: str
    issuer: str
    client_id: str
    client_secret: str

class IdentityProvider(BaseApiModel):
    id: str
    type: str
    name: str
    issuer: str
    client_id: str
