from typing import Dict, Any, Optional
from enum import Enum
from pydantic import Field
from models.common import BaseApiModel, TimestampMixin

class IntegrationPlatform(str, Enum):
    DATADOG = "datadog"
    S3 = "s3"
    FIREHOSE = "firehose"

class CreateIntegrationRequest(BaseApiModel):
    platform: IntegrationPlatform
    enabled: bool
    config: Dict[str, Any]

class UpdateIntegrationRequest(BaseApiModel):
    enabled: bool
    config: Dict[str, Any]
    platform: Optional[IntegrationPlatform] = None  # Ignored by backend but can be sent

class EventStreamingIntegration(BaseApiModel, TimestampMixin):
    id: int
    account_id: str
    enabled: bool
    platform: IntegrationPlatform
    config: Dict[str, Any]
