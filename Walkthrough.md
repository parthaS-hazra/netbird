# Netbird API Automation Framework Walkthrough

## Project Overview

- **Project Name:** Netbird API Automation Framework
- **Core Stack:** Python 3.11, `pytest`, `requests`, `pydantic`, `pydantic-settings`
- **Primary Purpose:** This repository is a structured automation framework for testing the Netbird Management API. It organizes HTTP calls, request/response payloads, and validation rules so testers and engineers can assert that API endpoints behave correctly and safely.

---

## 1. Executive Summary (The “Big Picture”)

This codebase is like a kitchen that prepares and checks API requests instead of meals.

- The **chef** is the test runner (`pytest`).
- The **recipe book** is the Pydantic models in `models/`.
- The **cooking tools** are the HTTP client wrappers in `clients/`.
- The **service stations** are the API object classes in `api_objects/`.
- The **quality check** is the test code in `tests/`.

### Real-world analogy

Imagine a restaurant kitchen:
- `config/` decides what supplies arrive and how the kitchen is set up.
- `clients/` are the ovens and knives that send requests and wait for results.
- `api_objects/` are the stations like grill, prep, and plating — each station knows which endpoint to call.
- `models/` are the recipes that describe exactly how each dish must look.
- `tests/` are the critics tasting the food and saying if it matches the recipe.

This framework keeps API interactions separate from test logic so it is easier to extend, maintain, and understand.

---

## 2. The Folder Map (Directory Walkthrough)

### Root files
- `README.md`
  - Explains what the repo is, how to install it, and how to run tests.
- `requirements.txt`
  - Lists the Python dependencies needed to run the framework.
- `JENKINS_DIRECT_PIPELINE_SCRIPT.groovy`
  - A Declarative Pipeline script configured for automated test runs, parameterization (scope, timeout, coverage, code quality), and cleanup.
- `JENKINS_WEB_UI_SETUP.md`
  - A comprehensive setup guide for creating and running the pipeline job in the Jenkins Web UI.

### `config/`
- `config/settings.py`
  - Loads runtime configuration from `.env`.
  - Defines values like `NETBIRD_BASE_URL`, `NETBIRD_API_TOKEN`, and `TIMEOUT`.
  - Exposes a shared singleton `settings` object imported elsewhere.

Why it exists:
- Keeps environment and runtime configuration in one place.
- Prevents hard-coding secrets or URLs deep inside the code.

### `clients/`
- `clients/base_client.py`
  - Wraps `requests.Session`.
  - Adds shared headers, authentication token injection, retries, timeout handling, and logging.
  - Provides common methods: `get()`, `post()`, `put()`, `delete()`.

Why it exists:
- Centralizes HTTP behavior so all API calls behave consistently.
- Makes it easy to change timeout, retry logic, or auth behavior in one place.

### `api_objects/`
- `api_objects/instance_api.py`
- `api_objects/identity_providers_api.py`
- `api_objects/event_streaming_api.py`
- `api_objects/jobs_api.py`

Why it exists:
- Each file maps one domain of the Netbird API.
- These classes know endpoint paths and how to turn Pydantic model objects into JSON.
- They isolate request routing from tests.

Example:
- `InstanceAPI.setup_instance()` calls `POST api/setup`
- `EventStreamingAPI.create_integration()` calls `POST api/event-streaming`

### `models/`
- `models/common.py`
- `models/instance.py`
- `models/identity_providers.py`
- `models/event_streaming.py`
- `models/jobs.py`

Why it exists:
- Defines the shape of request and response payloads.
- Uses Pydantic models to validate JSON both before sending and after receiving.
- Prevents tests from passing invalid data silently.

Example:
- `SetupInstanceRequest` defines required fields for onboarding an instance.
- `CreateIdentityProviderRequest` defines the fields needed to create an identity provider.

### `tests/`
- `tests/conftest.py`
- `tests/test_instance.py`
- `tests/test_identity_providers.py`
- `tests/test_event_streaming.py`
- `tests/test_jobs.py`

Why it exists:
- Contains the actual checks that verify API behavior.
- Uses `pytest` fixtures to build clients and API object instances.
- Provides lifecycle management and automatic cleanup.

---

## 3. Lifecycle of a Request (The Data Flow)

### High-level flow

1. `pytest` starts and loads fixtures.
2. `config/settings.py` reads environment values.
3. `clients/base_client.py` creates an HTTP client with auth headers.
4. `api_objects/*` methods call the underlying client.
5. The HTTP request goes to Netbird API.
6. The response returns.
7. Tests inspect the response and validate it with Pydantic models.

### Sequence diagram

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant Pytest as Pytest
    participant Settings as Settings
    participant BaseClient as BaseClient
    participant APIObject as API Object
    participant Netbird as Netbird API
    participant Model as Pydantic Model

    Dev->>Pytest: pytest -v tests/test_instance.py
    Pytest->>Settings: import config.settings
    Settings->>Settings: load .env values
    Pytest->>BaseClient: base_client fixture created
    BaseClient->>BaseClient: configure session headers + retries
    Pytest->>APIObject: instance_api fixture created
    APIObject->>BaseClient: call get_status()
    BaseClient->>Netbird: GET https://api.netbird.io/api/instance
    Netbird-->>BaseClient: HTTP 200 response
    BaseClient-->>APIObject: returns response
    APIObject-->>Pytest: response returned to test
    Pytest->>Model: validate JSON schema
    Model-->>Pytest: pass/fail
```

### Text-based flowchart

`pytest` -> `tests/conftest.py` -> `config/settings.py` -> `clients/base_client.py` -> `api_objects/*.py` -> Netbird API -> response -> `tests/*.py` -> `models/*.py`

---

## 4. Core Modules & Concepts Explained

### 1. Configuration Layer: `config/settings.py`

- Loads `.env` values using `pydantic-settings`.
- The `settings` object is a global configuration source.
- Important fields:
  - `NETBIRD_BASE_URL`
  - `NETBIRD_API_TOKEN`
  - `TIMEOUT`

Why it matters:
- All API calls use the same base URL and auth token.
- You can safely change environments by editing `.env`.

### 2. HTTP Client Layer: `clients/base_client.py`

This is the shared HTTP engine.

What it does:
- Builds a `requests.Session`
- Adds JSON headers
- Injects the API token into `Authorization`
- Adds retry behavior for transient server errors
- Logs requests and responses

Why it matters:
- Prevents repeated request setup in every API file.
- Makes it easy to trace every HTTP call through logs.
- Ensures consistent timeout and retry behavior.

### 3. API Object Layer: `api_objects/*.py`

Each class is responsible for one API domain.

Example:
- `InstanceAPI` handles `api/instance` and `api/setup`
- `IdentityProvidersAPI` handles `api/identity-providers`
- `EventStreamingAPI` handles `api/event-streaming`
- `JobsAPI` handles `api/peers/{peerId}/jobs`

What this layer gives you:
- A clean method interface for each endpoint
- Centralized endpoint paths
- JSON serialization using `model_dump(exclude_none=True)`

### 4. Data Models Layer: `models/*.py`

Each model is a Pydantic schema:
- `BaseApiModel` is the common base class
- Request models validate the shape of outbound payloads
- Response models validate inbound API output

Why it matters:
- Stops bad payloads before they reach the API
- Ensures response bodies contain expected fields and types
- Makes tests safer and more explanatory

---

## 5. A Day in the Life: Common Workflows

### Workflow 1: Add a new feature or test case

Suppose you want to add support for a new endpoint.

1. **Create or update a model**
   - Add the request/response schema in `models/<feature>.py`
   - Example: `models/new_feature.py`

2. **Add an API object method**
   - Add a method inside `api_objects/<feature>_api.py`
   - Example:
     ```python
     def create_new_feature(self, payload: CreateNewFeatureRequest):
         return self.client.post("api/new-feature", json=payload.model_dump(exclude_none=True))
     ```

3. **Register a fixture**
   - In `tests/conftest.py`, create a new fixture that returns the new API object:
     ```python
     @pytest.fixture(scope="session")
     def new_feature_api(base_client: BaseClient) -> NewFeatureAPI:
         return NewFeatureAPI(base_client)
     ```

4. **Write tests**
   - Add a new file under `tests/` or update an existing test file.
   - Use `pytest.mark.parametrize(...)` if you want many input combinations.
   - Use the fixture and model validation like the existing tests.

5. **Run the test**
   - `pytest -v tests/test_new_feature.py`

### Workflow 2: Debug a common error or read logs

#### Common error: authentication failure
- If the framework cannot authenticate, the session-level fixture in `tests/conftest.py` will fail early.
- Fix:
  1. Open `.env`
  2. Set `NETBIRD_API_TOKEN=<your-token>`
  3. Re-run:
     ```bash
     pytest -v
     ```

#### Common error: response validation failure
- When a Pydantic model rejects a response, the test will fail with a schema error.
- Fix:
  - Check the endpoint path in `api_objects/*`
  - Check payload shape in `models/*`
  - Compare the actual API JSON against the model fields

#### Read logs
- Run with live logging to see request/response activity:
  ```bash
  pytest -s --log-cli-level=INFO
  ```
- The logs come from `clients/base_client.py`:
  - `REQ: METHOD URL`
  - `RES: status_code [elapsed]`
  - Optional body details in debug mode

---

## 6. Glossary of Terms

- `BaseClient`
  - Shared HTTP wrapper around `requests.Session`.
- `API Object`
  - A service-level class that encapsulates endpoint methods.
- `Pydantic Model`
  - A schema used to validate JSON payloads and responses.
- `fixture`
  - A reusable test object provided by `pytest`.
- `autouse fixture`
  - A fixture that runs automatically in every test session.
- `model_dump(exclude_none=True)`
  - Converts a Pydantic model to JSON, removing fields with `None`.
- `model_validate(...)`
  - Validates a Python dict against a Pydantic schema.
- `endpoint`
  - The URL path for an API call, such as `api/setup`.
- `payload`
  - The JSON body sent in a request.
- `response`
  - The JSON or HTTP status returned by the API.
- `retry_strategy`
  - Logic that automatically retries failed HTTP requests for transient errors.

---

## 7. CI/CD Integration (Jenkins Pipeline)

For continuous integration, we provide a complete declarative pipeline that automates setting up the workspace, verifying coding standards, running tests, and reporting outcomes.

### Pipeline Stages Workflow

The pipeline is split into logical stages executed in order:
1. **Validate Parameters**: Checks that parameters (like `NETBIRD_BASE_URL` and `TIMEOUT`) are correctly formatted.
2. **Checkout Source**: Clones the NetBird test repository.
3. **Setup Environment & Install Dependencies**: Initializes a fresh virtual environment (`.venv`) and installs the packages from `requirements.txt` along with testing dependencies (`pytest`, `pytest-cov`, `pytest-timeout`, etc.).
4. **Code Quality**: Conditionally runs `black`, `isort`, and `flake8` to enforce codebase hygiene.
5. **Configure API**: Writes transient parameters to `.env` securely.
6. **Run Tests**: Executes `pytest` targeting the selected `TEST_SCOPE` (e.g. `instance`, `jobs`, or all) with coverage.
7. **Coverage Report**: Computes testing metrics and builds HTML logs under `htmlcov/`.
8. **Archive Results**: Saves coverage reports and JUnit XML test files.
9. **Build Summary & Post-build Cleanup**: Outputs a run summary and deletes the `.env` configuration file to ensure token protection.

See the detailed **[JENKINS_WEB_UI_SETUP.md](file:///Users/user/Desktop/Project/Netbird/netbird_api_framework/JENKINS_WEB_UI_SETUP.md)** file for a quick setup guide.

---

## Quick-start for a New Contributor

1. Clone the repo
2. Create and activate a Python virtual environment
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Copy `.env.example` to `.env` and add your credentials
5. Run a focused test:
   ```bash
   pytest -v tests/test_instance.py
   ```

---

## Final note

This codebase is designed to help you add API coverage without mixing test logic and request logic. The clean separation between configuration, HTTP handling, endpoint classes, and data validation makes it easy to grow the suite over time.
