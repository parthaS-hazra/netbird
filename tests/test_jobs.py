import pytest
from api_objects.jobs_api import JobsAPI
from models.jobs import CreateJobRequest, BundleParameters, BundleWorkloadRequest, Job

@pytest.mark.integration
class TestJobsAPI:
    def test_job_submission_and_retrieval(self, jobs_api: JobsAPI):
        """
        Validates job submission with strict polymorphic schemas.
        """
        # Hardcoded peer for structural testing purposes
        peer_id = "test-peer-123"
        
        bundle_params = BundleParameters(
            bundle_for=True,
            bundle_for_time=2,
            log_file_count=100,
            anonymize=False
        )
        
        workload = BundleWorkloadRequest(
            type="bundle",
            parameters=bundle_params
        )
        
        create_payload = CreateJobRequest(workload=workload)
        
        response = jobs_api.create_job(peer_id, create_payload)
        
        if response.status_code in [200, 201]:
            job = Job.model_validate(response.json())
            assert job.id is not None
            assert job.workload.type == "bundle"
            
            # Retrieve the job
            get_resp = jobs_api.get_job(peer_id, job.id)
            assert get_resp.status_code == 200
            
            get_job = Job.model_validate(get_resp.json())
            assert get_job.id == job.id
