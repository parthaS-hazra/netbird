from typing import Optional
from pydantic import Field
from models.common import BaseApiModel

class InstanceStatus(BaseApiModel):
    setup_required: bool

class VersionInfo(BaseApiModel):
    management_current_version: str
    dashboard_available_version: str
    management_available_version: str
    management_update_available: bool

class SetupInstanceRequest(BaseApiModel):
    email: str = Field(..., description="Email address for the admin user")
    password: str = Field(..., min_length=8, description="Password for the admin user")
    name: str = Field(..., description="Display name for the admin user")
    create_pat: Optional[bool] = Field(default=None, description="If true, create a PAT for the new owner user")
    pat_expire_in: Optional[int] = Field(default=None, ge=1, le=365, description="Expiration of the PAT in days")

class SetupInstanceResponse(BaseApiModel):
    user_id: str
    email: str
    personal_access_token: Optional[str] = None
