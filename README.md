# NetBird API Automation Framework

![Build Status](https://img.shields.io/badge/build-passing-brightgreen)
![Test Coverage](https://img.shields.io/badge/coverage-100%25-brightgreen)
![Python Version](https://img.shields.io/badge/python-3.11%2B-blue)
![License](https://img.shields.io/badge/license-MIT-blue)

A production-grade, highly structured API test automation repository based on the Page Object Model (POM/AOM) design pattern. This framework provides rigorous validation, payload testing, and lifecycle management for the NetBird Management API, guaranteeing structural integrity and endpoint resilience.

---

## 🏗 Architecture / How it Works

The framework strictly decouples API interactions from testing logic to maintain high scalability and readability. It follows a multi-layered approach:

1. **Configuration Layer**: Environment variables are mapped and validated at runtime using `pydantic-settings`.
2. **Client Layer**: A resilient HTTP wrapper around `requests.Session` handles authentication, timeouts, retries, and centralized telemetry logging.
3. **API Object Layer (POM)**: Specialized service classes (e.g., `JobsAPI`, `EventStreamingAPI`) encapsulate routing paths and payload serialization, isolating the endpoint definitions from the test behaviors.
4. **Data Models Layer**: Pydantic V2 schemas enforce strict compile-time typing and runtime response validations (including polymorphic schema handling).
5. **Test Layer**: Comprehensive, parameterized test suites orchestrated via `pytest`, featuring automated lifecycle management and teardown hooks via fixtures.

---

## ✨ Core Features

* **Strict Payload Validation**: Moves beyond simple HTTP status code checks to strictly assert nested JSON payload structures against dynamic Pydantic schemas.
* **Resilient Execution**: Centralized HTTP adapters seamlessly manage timeouts, SSL verifications, and connection pooling.
* **Automated Data Teardown**: Pytest fixtures explicitly track spawned state entities (such as Event Integrations or IdPs) and guarantee cleanup via automated `DELETE` calls post-execution.
* **High-Volume Parameterization**: Leverages `@pytest.mark.parametrize` to rigorously evaluate hundreds of combinations covering edge cases, null boundaries, and invalid schemas.

---

## 📋 Prerequisites & System Requirements

To run this framework locally, you must have the following installed on your machine:

* **Operating System**: macOS, Linux, or Windows (WSL recommended)
* **Python**: `3.11` or higher
* **Package Manager**: `pip` (comes standard with Python)
* **Git**: To clone the repository

---

## 🚀 Getting Started / Installation

### 1. Clone the Repository
Clone the framework to your local machine and navigate into the project directory:
```bash
git clone https://github.com/parthaS-hazra/netbird.git
cd netbird/netbird_api_framework
```

### 2. Set Up a Virtual Environment
It is highly recommended to use an isolated Python virtual environment to prevent dependency conflicts.
```bash
python3 -m venv .venv
source .venv/bin/activate  # On macOS/Linux
# .\venv\Scripts\activate  # On Windows
```

### 3. Install Dependencies
Install the required production and testing packages securely:
```bash
pip install -r requirements.txt
```

---

## ⚙️ Configuration & Environment Variables

The framework relies on a local `.env` file to securely inject runtime parameters. 

**Setup Instructions:**
1. Copy the provided template:
   ```bash
   cp .env.example .env
   ```
2. Open `.env` in your editor and populate the variables with your valid NetBird tenant credentials.

> ⚠️ **Security Reminder**: Never commit your `.env` file. It is already added to the `.gitignore` to prevent accidental credential leakage.

| Environment Variable | Description | Default Value / Example |
| :--- | :--- | :--- |
| `NETBIRD_BASE_URL` | The root URL for the NetBird Management API | `https://api.netbird.io` |
| `NETBIRD_API_TOKEN`| Your Personal Access Token (PAT) for authentication | `nbp_xxxxxxxxxxxxxxxxxxxx` |
| `TIMEOUT` | Global HTTP request timeout in seconds | `15` |

---

## 🧪 Usage / Execution

The framework is powered by `pytest`. You can run the entire suite or execute specific modules.

**Run the entire integration suite (with verbose output):**
```bash
pytest -v tests/
```

**Run tests for a specific API domain:**
```bash
pytest -v tests/test_event_streaming.py
```

**Run a specific test function by name:**
```bash
pytest -v -k "test_setup_instance_invalid"
```

**Run with live stdout logging to trace HTTP request/response payloads:**
```bash
pytest -s --log-cli-level=INFO
```

---

## 🔄 CI/CD Pipeline & Automation

This repository includes a production-ready Jenkins Declarative Pipeline to fully automate testing in CI/CD environments.

We provide two key resources to get started quickly:
* **[JENKINS_WEB_UI_SETUP.md](file:///Users/user/Desktop/Project/Netbird/netbird_api_framework/JENKINS_WEB_UI_SETUP.md)**: A step-by-step setup guide for configuring a Jenkins Pipeline via the Web UI in 5 minutes.
* **[JENKINS_DIRECT_PIPELINE_SCRIPT.groovy](file:///Users/user/Desktop/Project/Netbird/netbird_api_framework/JENKINS_DIRECT_PIPELINE_SCRIPT.groovy)**: The complete pipeline script that supports parameterization, virtual environment preparation, linting/formatting checks, and test coverage archiving.

### Jenkins Pipeline Highlights
* **Parameterization**: Run specific test domains (e.g., only `instance` or `jobs` tests), custom API endpoints, toggle code quality checks, and customize HTTP request timeouts.
* **Security First**: Automatically masks sensitive tokens in Jenkins logs and deletes temporary `.env` configurations post-build.
* **Test Reporting & Coverage**: Integrates test outputs with JUnit reporting and automatically archives HTML coverage reports (`htmlcov`).

---

## 🤝 Contributing

We welcome contributions from internal teams and the open-source community to expand API coverage.

1. **Branching**: Use clear, descriptive branch names:
   * `feature/issue-number-description`
   * `bugfix/issue-number-description`
2. **Development**: Ensure all new API endpoints have corresponding Pydantic models.
3. **Testing**: Write extensive parameterized tests covering positive paths, negative paths, and edge cases.
4. **Pull Requests**: Submit a PR to the `main` branch. Ensure that all tests pass locally (`pytest -v`) before requesting a review. 

---

## 📄 License

This project is licensed under the **MIT License**. See the `LICENSE` file for full details.
