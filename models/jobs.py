from typing import Optional, Literal, Union
from datetime import datetime
from pydantic import Field
from models.common import BaseApiModel

class JobStatus(str):
    PENDING = "pending"
    SUCCEEDED = "succeeded"
    FAILED = "failed"

class BundleParameters(BaseApiModel):
    bundle_for: bool
    bundle_for_time: int
    log_file_count: int
    anonymize: bool

class BundleWorkloadRequest(BaseApiModel):
    type: Literal["bundle"]
    parameters: BundleParameters

class BundleWorkloadResponse(BaseApiModel):
    type: Literal["bundle"]
    parameters: BundleParameters
    result: dict  # Contains 'upload_key'

WorkloadRequest = BundleWorkloadRequest # In future could be Union[BundleWorkloadRequest, OtherWorkload]
WorkloadResponse = BundleWorkloadResponse # Union[BundleWorkloadResponse, OtherWorkloadResponse]

class CreateJobRequest(BaseApiModel):
    workload: WorkloadRequest = Field(..., discriminator="type")

class Job(BaseApiModel):
    id: str
    created_at: datetime
    completed_at: Optional[datetime] = None
    triggered_by: str
    status: str
    failed_reason: Optional[str] = None
    workload: WorkloadResponse = Field(..., discriminator="type")
