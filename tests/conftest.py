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

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Session-level preflight: verify authentication before any test runs.
# This is an autouse fixture so it runs automatically for every test session.
# If the token is wrong, the entire suite is aborted immediately with a clear
# error message instead of silently producing 77 false-positive passes.
# ---------------------------------------------------------------------------

@pytest.fixture(scope="session", autouse=True)
def verify_authentication(base_client: BaseClient) -> None:
    """
    Preflight check: call a known authenticated endpoint and fail the entire
    session early if the API token is invalid (401) or missing.
    Endpoint: GET /api/identity-providers — always requires auth.
    """
    response = base_client.get("api/identity-providers")
    if response.status_code == 401:
        pytest.fail(
            "\n\n"
            "╔══════════════════════════════════════════════════════════════╗\n"
            "║          ⛔  AUTHENTICATION FAILURE — SESSION ABORTED        ║\n"
            "╠══════════════════════════════════════════════════════════════╣\n"
            "║  The API returned HTTP 401 Unauthorized.                     ║\n"
            "║  Your NETBIRD_API_TOKEN is missing or invalid.               ║\n"
            "║                                                              ║\n"
            "║  Fix:                                                        ║\n"
            "║    1. Open your .env file                                    ║\n"
            "║    2. Set NETBIRD_API_TOKEN to a valid Personal Access Token ║\n"
            "║    3. Re-run: pytest -v                                      ║\n"
            "╚══════════════════════════════════════════════════════════════╝"
        )
    logger.info(f"✅ Authentication check passed (HTTP {response.status_code})")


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
