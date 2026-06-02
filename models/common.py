from typing import Any, Dict
from pydantic import BaseModel, ConfigDict
from datetime import datetime

class BaseApiModel(BaseModel):
    """
    Base model for all API models, defining common configuration for Pydantic V2.
    """
    model_config = ConfigDict(
        populate_by_name=True,
        extra="ignore"
    )

class TimestampMixin(BaseModel):
    """
    Mixin for models containing standard created/updated timestamps.
    """
    created_at: datetime
    updated_at: datetime
