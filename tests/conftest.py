import pytest
import logging
from typing import Generator
from clients.base_client import BaseClient
from api_objects.event_streaming_api import EventStreamingAPI
from api_objects.identity_providers_api import IdentityProvidersAPI
from api_objects.jobs_api import JobsAPI
from api_objects.instance_api import InstanceAPI

# Setup root logger for pytest output
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")

@pytest.fixture(scope="session")
def base_client() -> BaseClient:
    """Provides a configured HTTP client for the entire test session."""
    return BaseClient()

@pytest.fixture(scope="session")
def event_streaming_api(base_client: BaseClient) -> EventStreamingAPI:
    return EventStreamingAPI(base_client)

@pytest.fixture(scope="session")
def identity_providers_api(base_client: BaseClient) -> IdentityProvidersAPI:
    return IdentityProvidersAPI(base_client)

@pytest.fixture(scope="session")
def jobs_api(base_client: BaseClient) -> JobsAPI:
    return JobsAPI(base_client)

@pytest.fixture(scope="session")
def instance_api(base_client: BaseClient) -> InstanceAPI:
    return InstanceAPI(base_client)

@pytest.fixture
def managed_event_integration(event_streaming_api: EventStreamingAPI) -> Generator[dict, None, None]:
    """
    Tracks created event streaming integrations and ensures they are deleted post-test.
    Yields a state dictionary to append IDs.
    """
    state = {"created_ids": []}
    yield state
    
    # Teardown logic
    for integration_id in state["created_ids"]:
        logging.info(f"Teardown: Deleting Event Integration {integration_id}")
        event_streaming_api.delete_integration(integration_id)

@pytest.fixture
def managed_idp(identity_providers_api: IdentityProvidersAPI) -> Generator[dict, None, None]:
    """
    Tracks created identity providers and ensures they are deleted post-test.
    Yields a state dictionary to append IDs.
    """
    state = {"created_ids": []}
    yield state
    
    # Teardown logic
    for idp_id in state["created_ids"]:
        logging.info(f"Teardown: Deleting Identity Provider {idp_id}")
        identity_providers_api.delete_identity_provider(idp_id)
